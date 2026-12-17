"""The web application: routes and page data. Every number shown comes from a package function called in ``chain``.

Single user, one computer: no login. Requests whose Host header is not this computer are refused unless the
application was started with the explicit flag for other addresses, and every form carries a token.
"""

from __future__ import annotations

import secrets
import tempfile
import threading
from pathlib import Path
from urllib.parse import quote, urlencode

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from ..core import GencubeError, find_repo_root, import_overlay, part_status, template_for
from ..core.completeness import format_upload
from ..core.i18n import LANGS
from ..core.io import dump_model, to_yaml
from ..core.store import is_inside
from ..core.values import local
from . import builder as B
from . import md, svg
from . import status as S
from .chain import PAGE_OF, STAGES, Chain, Row, Settings, mech_row, mech_status
from .missions import SIDE_FILES, Registry, mission_from_form
from .text import num, t

HERE = Path(__file__).parent
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1", "[::1]", "testserver"}
MISSION_PAGES = ("overview", "build", "plan", "backbone", "adapters", "mechanical", "analysis", "documents", "regulatory", "spectrum", "fsw", "findings")
STAGE_OF_PAGE = {page: stage for stage, page in PAGE_OF.items()}
FSW_FILES = ("units.yaml", "mode_table.yaml", "fdir_limits.yaml", "housekeeping.yaml", "dictionary.yaml", "pus_mapping.yaml", "pus_mapping.md", "report.yaml",
             "HOOKS.md", "README.md")
HW_FILES = {"net": ("{id}.net", "text/plain"), "nets.csv": ("{id}.nets.csv", "text/csv"), "links.csv": ("{id}.links.csv", "text/csv"),
            "bom.csv": ("{id}.bom.csv", "text/csv"), "drawing.svg": ("{id}.drawing.svg", "image/svg+xml"), "kicad_pcb": ("{id}.kicad_pcb", "text/plain")}


class State:
    def __init__(self, settings: Settings, allow_remote: bool = False):
        self.settings = settings
        self.allow_remote = allow_remote
        self.registry = Registry(settings.root, settings.workdir)
        self.token = secrets.token_urlsafe(24)
        self.version = 0                      # raised when the private store changes, so that cached results are dropped
        self._chains: dict[str, tuple[tuple, Chain]] = {}
        self._parts: tuple[int, list[dict]] | None = None
        self._lock = threading.Lock()

    def chain(self, key: str) -> Chain | None:
        entry = self.registry.get(key)
        if entry is None:
            return None
        stamp = (entry.stamp(), self.version)
        with self._lock:
            cached = self._chains.get(key)
            if cached is None or cached[0] != stamp:
                cached = (stamp, Chain(self.settings, entry))
                self._chains[key] = cached
            return cached[1]

    def parts(self) -> list[dict]:
        """One line per catalogue part, for the catalogue page. With the private store off, only public records are read."""
        with self._lock:
            if self._parts is None or self._parts[0] != self.version:
                cat = self.settings.catalogue()
                rows = []
                for part_id in cat.ids("part"):
                    try:
                        loaded = cat.load("part", part_id)
                        part, status = loaded.model, part_status(cat, part_id)
                    except Exception as exc:   # a record that does not load is listed as such
                        rows.append({"id": part_id, "error": str(exc)[:200], "vendor": "", "model": "", "category": "", "groups": [], "complete": False, "export": "unknown",
                                     "private_only": False, "open_hardware": False})
                        continue
                    rows.append({"id": part.id, "vendor": part.identity.vendor, "model": part.identity.model, "category": str(part.category), "complete": status.complete,
                                 "groups": [{"group": str(g.group), "state": str(g.status), "held_in": g.held_in, "needs": len(g.needs_upload)} for g in status.groups],
                                 "export": str(part.export_control.status), "open_hardware": part.open_hardware, "private_only": loaded.has_private and not loaded.has_public,
                                 "has_private": loaded.has_private})
                self._parts = (self.version, rows)
            return self._parts[1]


def create_app(root: str | Path | None = None, private: str | Path | None = None, workdir: str | Path | None = None, today=None,
               default_mission: str | None = None, allow_remote: bool = False) -> Starlette:
    """Build the application. ``private=None`` keeps the private store out (public tier only)."""
    root = Path(root).resolve() if root else find_repo_root()
    workdir = Path(workdir).expanduser().resolve() if workdir else Path(tempfile.mkdtemp(prefix="gencube-web-"))
    if is_inside(workdir, root):
        raise GencubeError("error.private_in_repo", path=str(workdir), repo=str(root))
    workdir.mkdir(parents=True, exist_ok=True)
    settings = Settings(root=root, workdir=workdir, private=Path(private).expanduser().resolve() if private else None, today=today, default_mission=default_mission)
    state = State(settings, allow_remote)
    env = Environment(loader=FileSystemLoader(HERE / "templates"), autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)
    views = Views(state, env)
    routes = [
        Route("/", views.start),
        Route("/missions/new", views.mission_new),
        Route("/missions/create", views.mission_create, methods=["POST"]),
        Route("/missions/open", views.mission_open, methods=["POST"]),
        Route("/missions/upload", views.mission_upload, methods=["POST"]),
        Route("/catalogue", views.catalogue),
        Route("/catalogue/{part_id}", views.part),
        Route("/catalogue/{part_id}/template.yaml", views.part_template),
        Route("/catalogue/{part_id}/define", views.part_define, methods=["POST"]),
        Route("/catalogue/{part_id}/attach", views.part_attach, methods=["POST"]),
        Route("/hw/{board}/{kind}", views.hw_file),
        Route("/m/{key}", views.overview),
        Route("/m/{key}/files", views.mission_files, methods=["POST"]),
        Route("/m/{key}/build", views.build),
        Route("/m/{key}/build/copy", views.build_copy, methods=["POST"]),
        Route("/m/{key}/build/mission", views.build_mission, methods=["POST"]),
        Route("/m/{key}/build/payload", views.build_payload, methods=["POST"]),
        Route("/m/{key}/build/part", views.build_part, methods=["POST"]),
        Route("/m/{key}/plan", views.plan),
        Route("/m/{key}/plan/{what}", views.plan_save, methods=["POST"]),
        Route("/m/{key}/backbone", views.backbone),
        Route("/m/{key}/adapters", views.adapters),
        Route("/m/{key}/adapters/{designator}.yaml", views.adapter_file),
        Route("/m/{key}/mechanical", views.mechanical),
        Route("/m/{key}/analysis", views.analysis),
        Route("/m/{key}/documents", views.documents),
        Route("/m/{key}/documents/{doc}/view", views.document),
        Route("/m/{key}/documents/{doc}/file.{ext}", views.document_file),
        Route("/m/{key}/regulatory", views.regulatory),
        Route("/m/{key}/regulatory/{name}/view", views.regulatory_doc),
        Route("/m/{key}/regulatory/{name}/file.md", views.regulatory_file),
        Route("/m/{key}/spectrum", views.spectrum),
        Route("/m/{key}/fsw", views.fsw),
        Route("/m/{key}/fsw/file/{name:path}", views.fsw_file),
        Route("/m/{key}/findings", views.findings),
        Route("/m/{key}/findings.md", views.findings_file),
        Mount("/static", StaticFiles(directory=HERE / "static"), name="static"),
    ]
    def not_found(request: Request, exc: Exception) -> Response:
        return views.missing(request, str(exc))

    def refused(request: Request, exc: Exception) -> Response:
        return views.render(request, "message.html", status_code=403, title=t("error.refused_title", views.lang(request)), text=t("error.refused", views.lang(request)))

    app = Starlette(routes=routes, exception_handlers={NotFound: not_found, PermissionError: refused})
    app.state.gencube = state
    app.add_middleware(LocalOnly, state=state)
    return app


class LocalOnly:
    """Refuse a request whose Host header names another machine, unless the application was started for other addresses."""

    def __init__(self, app, state: State):
        self.app, self.state = app, state

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and not self.state.allow_remote:
            host = dict(scope["headers"]).get(b"host", b"").decode("latin-1")
            name = host.rsplit(":", 1)[0] if not host.endswith("]") else host
            if name not in LOCAL_HOSTS:
                await PlainTextResponse("GenCube web: this address is not served. Start with --allow-remote to serve other addresses.", status_code=403)(scope, receive, send)
                return
        await self.app(scope, receive, send)


class NotFound(Exception):
    pass


class Views:
    def __init__(self, state: State, env: Environment):
        self.state, self.env = state, env

    # -- shared -------------------------------------------------------------------------------------
    def lang(self, request: Request) -> str:
        lang = request.query_params.get("lang") or request.cookies.get("lang") or "en"
        return lang if lang in LANGS else "en"

    def render(self, request: Request, template: str, chain: Chain | None = None, page: str = "", status_code: int = 200, **ctx) -> Response:
        lang = self.lang(request)
        settings = self.state.settings

        def tr(key: str, **params) -> str:
            return t(key, lang, **params)

        def url(path: str, **params) -> str:
            params = {k: v for k, v in params.items() if v not in (None, "")}
            return path + ("?" + urlencode(params) if params else "")

        def switch(to: str) -> str:
            params = {k: v for k, v in request.query_params.items() if k != "lang"}
            params["lang"] = to
            return request.url.path + "?" + urlencode(params)

        nav = None
        if chain is not None:
            nav = [{"page": p, "href": f"/m/{quote(chain.entry.key)}" + ("" if p == "overview" else f"/{p}"), "label": tr(f"nav.{p}"),
                    "status": chain.stage(STAGE_OF_PAGE[p]).status if p in STAGE_OF_PAGE else None} for p in MISSION_PAGES]
        def badge(status: str, word: str | None = None) -> Markup:
            return Markup('<span class="st st-{}"><span class="ic" aria-hidden="true">{}</span>{}</span>').format(status, S.ICON[status], word or t("status." + status, lang))

        base = dict(badge=badge, lang=lang, other_lang="fr" if lang == "en" else "en", tr=tr, url=url, switch=switch, n=lambda v, d=2: num(v, d, lang), loc=lambda v: local(v, lang) if v is not None else "",
                    S=S, icon=S.ICON, page=page, chain=chain, entry=chain.entry if chain else None, nav=nav, token=self.state.token,
                    private_on=settings.private is not None, rel=self.rel, message=request.query_params.get("msg"), error=request.query_params.get("err"))
        base.update(ctx)
        response = HTMLResponse(self.env.get_template(template).render(**base), status_code=status_code)
        if request.query_params.get("lang") in LANGS:
            response.set_cookie("lang", lang, samesite="lax")
        if chain is not None:
            response.set_cookie("mission", chain.entry.key, samesite="lax")
        return response

    def rel(self, path) -> str:
        """A path as shown to the user: relative to the repository when it is inside it."""
        if path is None:
            return ""
        path = Path(path)
        try:
            return str(path.relative_to(self.state.settings.root))
        except ValueError:
            return str(path)

    def chain(self, request: Request) -> Chain:
        chain = self.state.chain(request.path_params["key"])
        if chain is None:
            raise NotFound(request.path_params["key"])
        return chain

    def missing(self, request: Request, what: str) -> Response:
        return self.render(request, "message.html", status_code=404, title=t("error.not_found_title", self.lang(request)), text=t("error.not_found", self.lang(request), what=what))

    async def form(self, request: Request):
        form = await request.form()
        if form.get("token") != self.state.token:
            raise PermissionError("token")
        return form

    def back(self, path: str, msg: str | None = None, err: str | None = None) -> Response:
        params = {k: v for k, v in (("msg", msg), ("err", err)) if v}
        return RedirectResponse(path + ("?" + urlencode(params) if params else ""), status_code=303)

    # -- 1. start and missions ----------------------------------------------------------------------
    def start(self, request: Request) -> Response:
        registry = self.state.registry
        key = request.cookies.get("mission") or self.state.settings.default_mission
        if key not in registry.entries:
            key = self.state.settings.default_mission if self.state.settings.default_mission in registry.entries else next(iter(registry.entries), None)
        chain = self.state.chain(key) if key else None
        return self.render(request, "start.html", page="start", current=chain, strip=self.strip(chain) if chain else None, groups=registry.by_group())

    def strip(self, chain: Chain) -> list[dict]:
        out = []
        for stage in chain.stages():
            out.append({"name": stage.name, "status": stage.status, "href": f"/m/{quote(chain.entry.key)}/{PAGE_OF[stage.name]}", "counts": stage.counts(), "error": stage.error,
                        "open": sum(1 for r in stage.rows if r.status in S.OPEN), "total": len(stage.rows)})
        return out

    @staticmethod
    def profile_ids(cat) -> list[str]:
        """Profile ids as the mission file writes them (GC-A), not the file names (gc-a)."""
        out = []
        for name in cat.ids("profile"):
            try:
                out.append(cat.profile(name).id)
            except Exception:
                out.append(name)
        return out

    def mission_new(self, request: Request) -> Response:
        parts = [p for p in self.state.parts() if not p.get("error")]
        return self.render(request, "mission_new.html", page="start", parts=parts, sizes=("1U", "2U", "3U", "4U", "6U", "12U"), profiles=self.profile_ids(self.state.settings.catalogue()),
                           form=dict(request.query_params), rows=range(10))

    async def mission_create(self, request: Request) -> Response:
        form = dict(await self.form(request))
        try:
            entry = self.state.registry.store(mission_from_form(form, self.state.settings.today), self.state.settings.catalogue())
        except GencubeError as exc:
            return self.back("/missions/new", err=exc.message(self.lang(request)))
        except Exception as exc:   # a validation error names the field
            return self.back("/missions/new", err=str(exc)[:700])
        return self.back(f"/m/{quote(entry.key)}/build")

    async def mission_open(self, request: Request) -> Response:
        form = await self.form(request)
        try:
            entry = self.state.registry.open(str(form.get("path") or "").strip())
        except GencubeError as exc:
            return self.back("/", err=exc.message(self.lang(request)))
        return self.back(f"/m/{quote(entry.key)}")

    async def mission_upload(self, request: Request) -> Response:
        form = await self.form(request)
        upload = form.get("file")
        if upload is None or not getattr(upload, "filename", ""):
            return self.back("/", err=t("start.no_file", self.lang(request)))
        import yaml

        try:
            raw = yaml.safe_load((await upload.read()).decode("utf-8"))
            if not isinstance(raw, dict):
                raise ValueError(t("start.not_mission", self.lang(request)))
            entry = self.state.registry.store(raw, self.state.settings.catalogue())
        except GencubeError as exc:
            return self.back("/", err=exc.message(self.lang(request)))
        except Exception as exc:
            return self.back("/", err=str(exc)[:700])
        return self.back(f"/m/{quote(entry.key)}")

    async def mission_files(self, request: Request) -> Response:
        chain = self.chain(request)
        form = await self.form(request)
        try:
            for kind in SIDE_FILES:
                self.state.registry.set_companion(chain.entry, kind, str(form.get(kind) or "").strip() or None)
        except GencubeError as exc:
            return self.back(f"/m/{quote(chain.entry.key)}", err=exc.message(self.lang(request)))
        return self.back(f"/m/{quote(chain.entry.key)}", msg=t("overview.files_saved", self.lang(request)))

    def overview(self, request: Request) -> Response:
        chain = self.chain(request)
        conf = chain.stage("configurator")
        report = conf.data.get("report")
        stages = []
        for item, stage in zip(self.strip(chain), chain.stages()):
            item["rows"] = [r for r in stage.rows if r.status in S.OPEN][:4]
            stages.append(item)
        return self.render(request, "overview.html", chain, "overview", stages=stages, report=report, conf=conf, side=SIDE_FILES)

    # -- 1b. build: edit the mission and try parts against it -------------------------------------
    def build(self, request: Request) -> Response:
        chain = self.chain(request)
        entry, lang, settings = chain.entry, self.lang(request), self.state.settings
        cat = settings.catalogue()
        raw = B.read_raw(entry.path)
        raw.setdefault("identity", {}).setdefault("name", entry.name)
        raw.setdefault("orbit", {})
        conf = chain.stage("configurator")
        base = None if conf.error else conf.data["design"]
        rows = [r for r in self.state.parts() if not r.get("error")]
        q = request.query_params
        replace = q.get("replace") or None
        if replace and replace not in {p["designator"] for p in raw.get("parts") or []}:
            replace = None
        function = q.get("function") if q.get("function") in dict(B.FUNCTIONS) else None
        parts = B.part_rows(cat, raw, base) if base is not None else []
        if replace and not function:
            function = next((p["function"] for p in parts if p["designator"] == replace), None)
        candidates = B.try_parts(cat, raw, base, rows, dict(B.FUNCTIONS)[function], replace) if function and base is not None else None
        have = {}
        for p in parts:
            have[p["function"]] = have.get(p["function"], 0) + 1
        functions = [{"name": name, "count": sum(1 for r in rows if r["category"] in cats), "have": have.get(name, 0)} for name, cats in B.FUNCTIONS]
        function_of = {p["designator"]: p["function"] for p in parts}
        findings = []
        for note in (B._open(base) if base is not None else []):
            line = B._line(note)
            line.update(part=note.part, function=function_of.get(note.part))
            findings.append(line)
        findings.sort(key=lambda f: S.ORDER.index(f["status"]))
        pay = raw.get("payload") or {}
        contracts = []
        for cid in cat.ids("contract"):
            try:
                c = cat.contract(cid)
            except Exception:
                continue
            contracts.append({"id": c.id, "size": str(c.size), "profile": c.profile, "matches": str(c.size) == str(raw.get("size")) and c.profile == raw.get("profile"), "model": c})
        contracts.sort(key=lambda c: (not c["matches"], c["id"]))
        chosen = pay.get("contract") or next((c["id"] for c in contracts if c["matches"]), contracts[0]["id"] if contracts else "")
        limit = None
        model = next((c["model"] for c in contracts if c["id"] == chosen), None)
        if model is not None:
            vol = model.volume_mm.value if isinstance(model.volume_mm.value, list) else [None, None, None]
            limit = {"mass": f"{num(model.mass_max.value, 0, lang)} g" if model.mass_max.value is not None else "?",
                     "volume": [f"{num(v, 0, lang)} mm" if v is not None else "?" for v in vol],
                     "power": {rail: f"{num(v.value, 1, lang)} W" for rail, v in model.power.items() if v.value is not None},
                     "interfaces": [str(p) for p in model.data_interfaces], "thermal": str(model.thermal_class)}
        vol = (pay.get("volume_mm") or {}).get("value") if isinstance(pay.get("volume_mm"), dict) else pay.get("volume_mm")
        volume = [B.shown(v) for v in vol] if isinstance(vol, list) and len(vol) == 3 else ["", "", ""]
        try:
            port_names = {str(k): local(v.name, lang) for k, v in cat.port_classes().classes.items()}
        except Exception:
            port_names = {}
        return self.render(request, "build.html", chain, "build", raw=raw, can_edit=B.editable(entry, settings.workdir), problem=conf.error, parts=parts,
                           functions=functions, function=function, replace=replace, candidates=candidates, findings=findings, pay=pay, contracts=contracts,
                           chosen_contract=chosen, limit=limit, volume=volume, sizes=B.SIZES, orbits=B.ORBITS, rails=B.RAILS, thermal=B.THERMAL,
                           port_classes=[{"id": p, "name": port_names.get(p, "")} for p in B.PORT_CLASSES], profiles=self.profile_ids(cat), shown=B.shown,
                           default_stack=next((p["stack"] for p in raw.get("parts") or [] if p.get("stack")), "main"))

    async def build_copy(self, request: Request) -> Response:
        chain = self.chain(request)
        form = await self.form(request)
        page = "plan" if form.get("next") == "plan" else "build"
        try:
            entry = B.copy_for_edit(self.state.registry, chain.entry, self.state.settings.catalogue())
        except GencubeError as exc:
            return self.back(f"/m/{quote(chain.entry.key)}/build", err=exc.message(self.lang(request)))
        except Exception as exc:
            return self.back(f"/m/{quote(chain.entry.key)}/build", err=str(exc)[:700])
        return self.back(f"/m/{quote(entry.key)}/{page}", msg=t("build.copied", self.lang(request), path=str(entry.path)))

    async def _build_edit(self, request: Request, change, anchor: str, page: str = "build") -> Response:
        """Apply ``change(raw, form, catalogue) -> (raw, message)`` to an editable mission. Nothing is written when the result does not validate."""
        chain = self.chain(request)
        lang, entry = self.lang(request), chain.entry
        form = await self.form(request)
        here = f"/m/{quote(entry.key)}/{page}"
        if not B.editable(entry, self.state.settings.workdir):
            return self.back(here, err=t("build.not_editable", lang))
        cat = self.state.settings.catalogue()
        try:
            raw, message, extra = change(B.read_raw(entry.path), form, cat)
            B.save(self.state.registry, entry, raw, cat)
        except GencubeError as exc:
            return self.back(here, err=exc.message(lang))
        except KeyError as exc:
            return self.back(here, err=t("build.unknown_part", lang, part=str(exc).strip("'")))
        except Exception as exc:   # a validation error names the field
            return self.back(here, err=str(exc)[:700])
        query = {k: v for k, v in (("msg", message), *extra.items()) if v}
        return RedirectResponse(here + ("?" + urlencode(query) if query else "") + anchor, status_code=303)

    async def build_mission(self, request: Request) -> Response:
        lang = self.lang(request)
        return await self._build_edit(request, lambda raw, form, cat: (B.update_mission(raw, form), t("build.saved", lang), {}), "#b-mission")

    async def build_payload(self, request: Request) -> Response:
        lang = self.lang(request)
        return await self._build_edit(request, lambda raw, form, cat: (B.update_payload(raw, form), t("build.saved", lang), {}), "#b-payload")

    async def build_part(self, request: Request) -> Response:
        lang = self.lang(request)

        def change(raw, form, cat):
            action, designator = str(form.get("action") or ""), str(form.get("designator") or "").strip()
            if action == "add":
                out, name = B.add_part(raw, cat.part(str(form.get("part") or "")), designator, form.get("stack"), form.get("slot"))
                return out, t("build.added", lang, part=name), {"function": str(form.get("function") or "")}
            if action == "replace":
                return B.replace_part(raw, designator, cat.part(str(form.get("part") or ""))), t("build.replaced", lang, part=designator), {}
            if action == "remove":
                out, also = B.remove_part(raw, designator)
                return out, t("build.removed", lang, part=designator) + (" " + t("build.removed_also", lang, items=", ".join(also)) if also else ""), {}
            if action in ("up", "down"):
                return B.move_part(raw, designator, -1 if action == "up" else 1), t("build.moved", lang, part=designator), {}
            if action == "options":
                return B.set_options(raw, designator, {k[len("option_"):]: str(v) for k, v in form.items() if k.startswith("option_")}), t("build.saved", lang), {}
            raise ValueError(action)

        return await self._build_edit(request, change, "#b-parts")

    # -- 1c. plan: mode table, harness, radio plan, ground stations --------------------------------
    PLAN_CODES = ("mode", "duty", "harness", "radio", "power", "budget")

    def plan(self, request: Request) -> Response:
        chain = self.chain(request)
        entry, lang, settings = chain.entry, self.lang(request), self.state.settings
        cat = settings.catalogue()
        raw = B.read_raw(entry.path)
        units = B.units(raw)
        ops = raw.get("operations") or {}
        modes = []
        for mid, m in (ops.get("modes") or {}).items():
            name = m.get("name") or {}
            modes.append({"id": mid, "en": name.get("en", "") if isinstance(name, dict) else str(name), "fr": name.get("fr", "") if isinstance(name, dict) else "",
                          "duty": B.shown(m.get("duty")), "power": {u: B.shown(v) for u, v in (m.get("power_w") or {}).items()}})
        duties = [B._num(m["duty"]) for m in modes if m["duty"]]
        total = round(sum(d for d in duties if d is not None), 4)
        modes += [{"id": "", "en": "", "fr": "", "duty": "", "power": {}}]
        blank = lambda keys: [{k: "" for k in keys} for _ in range(B.BLANK_ROWS)]   # noqa: E731
        harness = [{"id": h.get("id", ""), "from": h.get("from", ""), "to": h.get("to", ""), "port_class": h.get("port_class") or "", "note": h.get("note") or ""}
                   for h in raw.get("harness") or []] + blank(("id", "from", "to", "port_class", "note"))
        radio = [{"id": r.get("id", ""), "radio": r.get("radio") or "", "direction": r.get("direction") or "both", "band": r.get("band") or "",
                  "service": r.get("service") or "", "frequency_mhz": B.shown(r.get("frequency_mhz")), "bandwidth_khz": B.shown(r.get("bandwidth_khz")),
                  "status": r.get("status") or "placeholder"} for r in raw.get("radio_plan") or []]
        radio += [{"id": "", "radio": "", "direction": "both", "band": "", "service": "", "frequency_mhz": "", "bandwidth_khz": "", "status": "placeholder"}
                  for _ in range(B.BLANK_ROWS)]
        stations = [{"name": g.get("name", ""), "latitude_deg": B.shown(g.get("latitude_deg")), "longitude_deg": B.shown(g.get("longitude_deg")),
                     "altitude_m": B.shown(g.get("altitude_m")), "bands": ", ".join(g.get("bands") or []), "operator": g.get("operator") or ""}
                    for g in raw.get("ground_stations") or []] + blank(("name", "latitude_deg", "longitude_deg", "altitude_m", "bands", "operator"))
        conf = chain.stage("configurator")
        findings = []
        if not conf.error:
            for note in B._open(conf.data["design"]):
                if any(word in note.code for word in self.PLAN_CODES):
                    findings.append(B._line(note))
            findings.sort(key=lambda f: S.ORDER.index(f["status"]))
        try:
            port_names = {str(k): local(v.name, lang) for k, v in cat.port_classes().classes.items()}
        except Exception:
            port_names = {}
        return self.render(request, "plan.html", chain, "plan", can_edit=B.editable(entry, settings.workdir), units=units, modes=modes,
                           initial=ops.get("initial_mode") or "", duty_sum=num(total, 3, lang) if duties else "-", duty_off=bool(duties) and abs(total - 1) > 0.005,
                           harness=harness, radio=radio, stations=stations, findings=findings, directions=B.DIRECTIONS, link_states=B.LINK_STATES,
                           part_names=[p["designator"] for p in raw.get("parts") or []],
                           port_classes=[{"id": p, "name": port_names.get(p, "")} for p in B.PORT_CLASSES])

    async def plan_save(self, request: Request) -> Response:
        lang = self.lang(request)
        what = request.path_params["what"]
        change = {"modes": B.update_modes, "harness": B.update_harness, "radio": B.update_radio, "stations": B.update_stations}.get(what)
        if change is None:
            return self.missing(request, what)
        return await self._build_edit(request, lambda raw, form, cat: (change(raw, form), t("build.saved", lang), {}), f"#p-{what}", page="plan")

    # -- 2. catalogue -------------------------------------------------------------------------------
    def catalogue(self, request: Request) -> Response:
        q = request.query_params
        rows = self.state.parts()
        flt = {k: q.get(k, "") for k in ("category", "vendor", "data", "export", "text")}
        shown = []
        for r in rows:
            if flt["category"] and r["category"] != flt["category"]:
                continue
            if flt["vendor"] and r["vendor"] != flt["vendor"]:
                continue
            if flt["data"] == "complete" and not r["complete"] or flt["data"] == "incomplete" and r["complete"]:
                continue
            if flt["data"] == "pins" and not any(g["group"] == "pins" and g["state"] == "complete" for g in r["groups"]):
                continue
            if flt["export"] and r["export"] != flt["export"]:
                continue
            if flt["text"] and flt["text"].lower() not in f"{r['id']} {r['vendor']} {r['model']}".lower():
                continue
            shown.append(r)
        return self.render(request, "catalogue.html", page="catalogue", rows=shown, total=len(rows), flt=flt,
                           categories=sorted({r["category"] for r in rows if r["category"]}), vendors=sorted({r["vendor"] for r in rows if r["vendor"]}),
                           exports=sorted({r["export"] for r in rows}), group_names=[g["group"] for g in rows[0]["groups"]] if rows and rows[0]["groups"] else [])

    def _part(self, request: Request):
        cat = self.state.settings.catalogue()
        part_id = request.path_params["part_id"]
        if not cat.has("part", part_id):
            raise NotFound(part_id)
        return cat, part_id

    def part(self, request: Request) -> Response:
        cat, part_id = self._part(request)
        lang = self.lang(request)
        loaded = cat.load("part", part_id)
        part, status = loaded.model, part_status(cat, part_id)
        groups = [{"group": str(g.group), "state": str(g.status), "held_in": g.held_in, "needs": [format_upload(i, lang) for i in g.needs_upload]} for g in status.groups]
        pins = [{"pin": name, "function": str(p.function), "vendor_name": p.vendor_name, "direction": str(p.direction), "level": p.level,
                 "voltage": (p.voltage.min, p.voltage.max) if p.voltage is not None and p.voltage.known else None, "tier": str(p.tier), "confidence": str(p.confidence or part.provenance.confidence or "")}
                for name, p in part.stack.pins.items()]
        template = template_for(cat, part_id, lang) if cat.private is not None else None
        return self.render(request, "part.html", page="catalogue", part=part, groups=groups, pins=pins, loaded=loaded, documents=status.documents, complete=status.complete,
                           fill_in=template, mass=part.mechanical.mass, size=part.mechanical.size_mm)

    def part_template(self, request: Request) -> Response:
        cat, part_id = self._part(request)
        return PlainTextResponse(template_for(cat, part_id, self.lang(request)), media_type="text/yaml; charset=utf-8",
                                 headers={"Content-Disposition": f'attachment; filename="{part_id}.fill-in.yaml"'})

    async def part_define(self, request: Request) -> Response:
        """Store a filled-in template in the PRIVATE store through ``import_overlay``. Never the public tree."""
        cat, part_id = self._part(request)
        lang = self.lang(request)
        form = await self.form(request)
        here = f"/catalogue/{quote(part_id)}"
        if cat.private is None:
            return self.back(here, err=t("error.no_private_store", lang))
        upload = form.get("file")
        text = (await upload.read()).decode("utf-8") if upload is not None and getattr(upload, "filename", "") else str(form.get("yaml") or "")
        if not text.strip():
            return self.back(here, err=t("part.nothing_given", lang))
        with tempfile.TemporaryDirectory(prefix="gencube-define-") as tmp:   # the text goes through a file outside the repository, then into the private store
            path = Path(tmp) / "define.yaml"
            path.write_text(text, encoding="utf-8")
            try:
                import yaml

                raw = yaml.safe_load(text)
                if not isinstance(raw, dict) or raw.get("id") != part_id:
                    return self.back(here, err=t("part.wrong_id", lang, part=part_id))
                _, stored = import_overlay(cat, path, str(form.get("source_title") or "").strip() or None, str(form.get("source_rev") or "").strip() or None,
                                           str(form.get("source_url") or "").strip() or None)
            except GencubeError as exc:
                return self.back(here, err=exc.message(lang))
            except Exception as exc:
                return self.back(here, err=str(exc)[:700])
        self.state.version += 1
        return self.back(here, msg=t("part.stored", lang, path=str(stored)))

    async def part_attach(self, request: Request) -> Response:
        cat, part_id = self._part(request)
        lang = self.lang(request)
        form = await self.form(request)
        here = f"/catalogue/{quote(part_id)}"
        if cat.private is None:
            return self.back(here, err=t("error.no_private_store", lang))
        upload = form.get("file")
        if upload is None or not getattr(upload, "filename", ""):
            return self.back(here, err=t("part.nothing_given", lang))
        with tempfile.TemporaryDirectory(prefix="gencube-attach-") as tmp:
            path = Path(tmp) / Path(upload.filename).name
            path.write_bytes(await upload.read())
            try:
                entry = cat.private.attach(part_id, path, str(form.get("title") or "").strip() or None)
            except GencubeError as exc:
                return self.back(here, err=exc.message(lang))
        self.state.version += 1
        return self.back(here, msg=t("part.attached", lang, file=entry["file"]))

    # -- 3. backbone and stack ----------------------------------------------------------------------
    def backbone(self, request: Request) -> Response:
        chain = self.chain(request)
        lang = self.lang(request)
        conf = chain.stage("configurator")
        if conf.error:
            return self.render(request, "stage_error.html", chain, "backbone", stage=conf)
        design, report, profile = conf.data["design"], conf.data["report"], conf.data["profile"]
        core = {pin: str(p.function) for pin, p in profile.pins.items()}
        profile_map = Markup(svg.pin_map({pin: "core" for pin in core}, {pin: f"{pin}: {fn}" for pin, fn in core.items()}, core, cell=26, caption=t("backbone.map_caption", lang, profile=profile.id)))
        rails = [{"function": str(fn), "min": r.min, "max": r.max, "confidence": str(r.confidence or "")} for fn, r in profile.electrical.rails.items()]
        stacks = []
        mech = chain.stage("mechanical")
        for name, plan in report["stacks"].items():
            check = design.checks.get(name)
            boards = []
            for a in [a for a in report["adapters"] if a.get("stack") == name]:
                item = dict(a)
                prop = check.adapters.get(a["designator"]) if check else None
                if a["status"] == "no_pin_table" or prop is None:
                    item["map"] = None
                else:
                    classes = {p: "match" for p in prop.mapped_pins}
                    classes.update({p: "open" for p in prop.blocked_pins})
                    classes.update({p: "linked" for p in prop.remapped})
                    classes.update({p: "hazard" for p in prop.hazard_pins})
                    titles = {p: f"{p}: {t('pin.' + c, lang)}" + (f" ({core[p]})" if p in core else "") + (f" -> {prop.remapped[p]}" if p in prop.remapped else "") for p, c in classes.items()}
                    item["map"] = Markup(svg.pin_map(classes, titles, cell=15, caption=t("backbone.board_caption", lang, board=a["designator"]), numbers=False))
                    item["counts"] = {c: sum(1 for v in classes.values() if v == c) for c in ("match", "linked", "open", "hazard")}
                boards.append(item)
            findings = [{"status": S.configurator_finding(f["code"], f["severity"]), "text": f["text"][lang]} for f in report["stack_checks"].get(name, {}).get("findings", [])]
            stacks.append({"name": name, "plan": plan, "boards": boards, "findings": findings, "pin_states": report["stack_checks"].get(name, {}).get("pin_states", {})})
        # the side view: one lane per column of the height budget
        lanes = []
        budget = report["height_budget"]
        runs = {r["stack"]: r for r in mech.data.get("runs", [])} if not mech.error else {}
        for col in budget["columns"]:
            blocks, ties, cursor = [], [], 0.0
            for name, plan in report["stacks"].items():
                if plan.get("column") != col["column"]:
                    continue
                origin = cursor
                for slot in plan["slots"]:
                    start = origin + slot["from_reference_end_mm"]
                    if slot["adapter_height_mm"]:
                        blocks.append({"kind": "adapter", "start_mm": start, "length_mm": slot["adapter_height_mm"], "label": "", "title": t("stack.adapter_title", lang, board=slot["designator"], blank=slot["adapter"], height=num(slot["adapter_height_mm"], 1, lang))})
                    blocks.append({"kind": "board", "start_mm": start + slot["adapter_height_mm"], "length_mm": slot["height_mm"] - slot["adapter_height_mm"], "label": slot["designator"],
                                   "sub": f"{num(slot['height_mm'], 1, lang)} mm", "title": f"{slot['designator']}: {slot['part']}, {num(slot['height_mm'], 1, lang)} mm"})
                run = runs.get(name)
                if run:
                    ties += [{"z_mm": origin + z, "proposed": False, "label": t("stack.tie", lang, z=num(z, 1, lang))} for z in run["result"].ties_mm]
                    ties += [{"z_mm": origin + z, "proposed": True, "label": t("stack.tie_proposed", lang, z=num(z, 1, lang))} for z in run["result"].proposed_ties_mm]
                cursor = origin + plan["height_mm"]
            if col.get("payload_mm"):
                blocks.append({"kind": "payload", "start_mm": cursor, "length_mm": col["payload_mm"], "label": t("stack.payload", lang)})
                cursor += col["payload_mm"]
            if col.get("margin_mm") and col["margin_mm"] > 0:
                blocks.append({"kind": "spare", "start_mm": cursor, "length_mm": col["margin_mm"], "label": t("stack.spare", lang)})
            lanes.append({"title": t("stack.lane", lang, column=col["column"], used=num(col["stacks_mm"] + (col.get("payload_mm") or 0), 1, lang)), "blocks": blocks, "ties": ties})
        stack_svg = Markup(svg.stack_view(lanes, budget.get("internal_length_mm"), lang, t("stack.caption", lang))) if lanes else None
        return self.render(request, "backbone.html", chain, "backbone", profile=profile, core=core, profile_map=profile_map, rails=rails, stacks=stacks, report=report,
                           stack_svg=stack_svg, budget=budget, conf=conf, pin_classes=("match", "linked", "open", "hazard"), pin_style=svg.PIN_STYLE)

    # -- 4. adapters --------------------------------------------------------------------------------
    def adapters(self, request: Request) -> Response:
        chain = self.chain(request)
        stage = chain.stage("electrical")
        if stage.error:
            return self.render(request, "stage_error.html", chain, "adapters", stage=stage)
        return self.render(request, "adapters.html", chain, "adapters", stage=stage, builds=stage.data["builds"], hw_files=list(HW_FILES))

    def adapter_file(self, request: Request) -> Response:
        chain = self.chain(request)
        design = chain.need("configurator").data["design"]
        build = design.builds.get(request.path_params["designator"])
        if build is None:
            raise NotFound(request.path_params["designator"])
        text = "# Adapter build proposed by gencube.configurator. A draft: not verified.\n" + to_yaml(dump_model(build))
        return PlainTextResponse(text, media_type="text/yaml; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{build.id}.yaml"'})

    def hw_file(self, request: Request) -> Response:
        """A generated file of one blank board (netlist, bill of materials, drawing), made by ``gencube.hw.export``."""
        from ..hw import board_ids, load_board
        from ..hw import export

        board_id, kind = request.path_params["board"], request.path_params["kind"]
        if board_id not in board_ids() or kind not in HW_FILES:
            raise NotFound(f"{board_id}/{kind}")
        board = load_board(board_id)
        lang = self.lang(request)
        text = {"net": export.kicad_netlist, "nets.csv": export.nets_csv, "links.csv": export.links_csv, "bom.csv": export.bom_csv, "kicad_pcb": export.kicad_pcb}.get(kind, lambda b: export.svg_drawing(b, lang=lang))(board)
        name, media = HW_FILES[kind]
        headers = {} if kind == "drawing.svg" else {"Content-Disposition": f'attachment; filename="{name.format(id=board_id)}"'}
        return Response(text, media_type=media + "; charset=utf-8", headers=headers)

    # -- 5. mechanical ------------------------------------------------------------------------------
    def mechanical(self, request: Request) -> Response:
        chain = self.chain(request)
        lang = self.lang(request)
        stage = chain.stage("mechanical")
        if stage.error:
            return self.render(request, "stage_error.html", chain, "mechanical", stage=stage)
        q = request.query_params
        views = []
        problem = None
        for run in stage.data["runs"]:
            name = run["stack"]
            shown, masses_text, tie_text = run, "", ""
            working = None
            try:
                working = chain.working_masses(name)
            except Exception:
                working = None
            if q.get("stack") == name and (q.get("masses") or q.get("tie")):
                masses_text, tie_text = q.get("masses", ""), q.get("tie", "")
                try:
                    masses = tuple(None if m.strip() in ("?", "") else float(m.replace(",", ".")) for m in masses_text.replace(";", " ").split()) if masses_text.strip() else None
                    ties = tuple(float(v.replace(",", ".")) for v in tie_text.replace(";", " ").split()) if tie_text.strip() else None
                    shown = chain.mech_run(name, masses, ties)
                except Exception as exc:
                    problem = t("mech.bad_input", lang, detail=str(exc)[:300])
            result = shown["result"]
            spans = [{"sp": sp, "status": S.FAILS if not sp.ok else (S.MEETS if result.complete else S.UNKNOWN)} for sp in result.spans]
            views.append({"name": name, "run": shown, "result": result, "status": mech_status(result), "row": mech_row(shown), "spans": spans, "lines": shown["lines"][lang],
                          "masses_text": masses_text, "tie_text": tie_text, "custom": shown is not run, "stations": shown["stations"],
                          "working": " ".join(f"{m:g}" for m in working) if working else None,
                          "proposed": " ".join(f"{z:g}" for z in result.proposed_ties_mm) if result.proposed_ties_mm else None})
        return self.render(request, "mechanical.html", chain, "mechanical", stage=stage, views=views, problem=problem)

    # -- 6. analysis --------------------------------------------------------------------------------
    def analysis(self, request: Request) -> Response:
        from ..analysis.i18n import t as an_t
        from .chain import check_label

        chain = self.chain(request)
        lang = self.lang(request)
        stage = chain.stage("analysis")
        if stage.error:
            return self.render(request, "stage_error.html", chain, "analysis", stage=stage)
        d = stage.data
        sections = []
        for analysis_id, res in d["results"].items():
            checks = [{"label": check_label(c, lang), "status": S.ANALYSIS[c.status], "word": an_t("status." + c.status, lang), "value": c.value, "unit": c.unit, "limit": c.limit, "margin": c.margin,
                       "margin_unit": c.margin_unit, "confidence": c.confidence, "note": an_t(c.note_key, lang, **c.params) if c.note_key else ""} for c in res.checks]
            sections.append({"id": analysis_id, "title": an_t("title." + analysis_id, lang), "status": S.ANALYSIS[res.worst], "word": an_t("status." + res.worst, lang), "checks": checks,
                             "outside": [an_t("cli.outside", lang, axis=o["axis"], value=o["value"], grid=o["grid"]) for o in res.outside],
                             "needed": [an_t(k, lang, **p) for k, p in res.needed], "assumptions": d["assumptions"].get(analysis_id, []), "missing_input": res.missing_input})
        design = d["design"]
        duties = design.duties() or {}
        power = d["results"]["power"].values
        modes = [{"name": chain_mode_name(design, m["id"], lang), "power_w": m["power_w"], "unknown": bool(m["unknown"]), "duty": duties.get(m["id"])} for m in d["modes"]]
        power_svg = Markup(svg.power_chart(modes, power.get("gen_min_w"), power.get("gen_mean_w"), lang)) if modes and power.get("gen_min_w") is not None else None
        decay_svg = Markup(svg.decay_chart(d["curve"], lang)) if d["curve"] and len(d["curve"]["points"]) > 1 else None
        return self.render(request, "analysis.html", chain, "analysis", stage=stage, sections=sections, d=d, power_svg=power_svg, decay_svg=decay_svg, modes=modes, power=power,
                           statement=an_t("cli.statement", lang), conf_word=lambda c: an_t("confidence." + c, lang) if an_t.has("confidence." + c, lang) else c)

    # -- 7. documents -------------------------------------------------------------------------------
    def documents(self, request: Request) -> Response:
        chain = self.chain(request)
        lang = self.lang(request)
        stage = chain.stage("documents")
        conf = chain.stage("configurator")
        docs = [] if stage.error else [{"id": doc_id, "title": doc.title.text(lang), "legal": doc.legal} for doc_id, doc in stage.data["docs"].items()]
        return self.render(request, "documents.html", chain, "documents", stage=stage, docs=docs, has_design=not conf.error, doc_langs=LANGS)

    def _document(self, request: Request, lang: str, kind: str = "md") -> tuple[str, str]:
        """Title and text of one document, in Markdown or YAML: written by the package's own writers."""
        chain = self.chain(request)
        doc_id = request.path_params["doc"]
        if doc_id == "design_report":
            from ..configurator import to_markdown
            from ..configurator import to_yaml as design_yaml

            design = chain.need("configurator").data["design"]
            return t("docs.design_report", lang), (design_yaml(design) if kind == "yaml" else to_markdown(design, lang))
        from ..generate.render import render_markdown, render_yaml

        docs = chain.need("documents").data["docs"]
        if doc_id not in docs:
            raise NotFound(doc_id)
        return docs[doc_id].title.text(lang), (render_yaml(docs[doc_id]) if kind == "yaml" else render_markdown(docs[doc_id], lang))

    def document(self, request: Request) -> Response:
        chain = self.chain(request)
        doc_lang = request.query_params.get("doc_lang") if request.query_params.get("doc_lang") in LANGS else self.lang(request)
        title, text = self._document(request, doc_lang)
        return self.render(request, "document.html", chain, "documents", title=title, body=Markup(md.to_html(text)), doc_lang=doc_lang, doc=request.path_params["doc"],
                           back=f"/m/{quote(chain.entry.key)}/documents", base=f"/m/{quote(chain.entry.key)}/documents/{quote(request.path_params['doc'])}", doc_langs=LANGS, has_yaml=True)

    def document_file(self, request: Request) -> Response:
        ext = request.path_params["ext"]
        doc = request.path_params["doc"]
        if ext == "yaml":
            _, text = self._document(request, "en", "yaml")
            return PlainTextResponse(text, media_type="text/yaml; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{doc}.yaml"'})
        lang = ext.split(".")[0]
        if ext not in ("en.md", "fr.md"):
            raise NotFound(ext)
        _, text = self._document(request, lang)
        return PlainTextResponse(text, media_type="text/markdown; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{doc}.{lang}.md"'})

    # -- 8. regulatory and spectrum -----------------------------------------------------------------
    def regulatory(self, request: Request) -> Response:
        from ..regulatory.i18n import notice
        from ..regulatory.i18n import t as reg_t

        chain = self.chain(request)
        lang = self.lang(request)
        stage = chain.stage("regulatory")
        if stage.error:
            return self.render(request, "stage_error.html", chain, "regulatory", stage=stage)
        pack = stage.data["pack"]
        route = pack.route.as_dict(lang)
        timeline = pack.timeline.as_dict(lang) if pack.timeline is not None else None
        debris = stage.data["debris"][lang]
        filings = []
        for n, result in enumerate(pack.results, 1):
            blanks = [{"label": f.definition.label[lang], "group": f.group.title[lang], "status": f.status, "word": reg_t("pack.status." + f.status, lang), "where": f.complete_at,
                       "undecided": f.undecided} for f in result.fields if f.status in ("missing", "to_write")]
            filings.append({"n": n, "id": result.definition.id, "title": result.definition.title[lang], "applies": {True: "yes", False: "no", None: "undecided"}[result.applies],
                            "applies_word": reg_t("pack.applies_" + {True: "yes", False: "no", None: "undecided"}[result.applies], lang), "counts": result.counts(), "blanks": blanks,
                            "status": S.NA if result.applies is False else (S.UNKNOWN if blanks else S.INFO), "paths": result.missing_paths()})
        totals = {k: sum(f["counts"][k] for f in filings) for k in ("filled", "missing", "to_write", "not_applicable")}
        return self.render(request, "regulatory.html", chain, "regulatory", stage=stage, route=route, timeline=timeline, debris=debris, filings=filings, totals=totals,
                           notice=notice(lang), reg=lambda key, **p: reg_t(key, lang, **p), pack=pack, debris_state=pack.debris.state)

    def _regulatory_text(self, request: Request, lang: str) -> tuple[str, str]:
        from ..regulatory.definitions import load_filings
        from ..regulatory.i18n import t as reg_t
        from ..regulatory.pack import evaluate, filing_markdown, index_markdown

        chain = self.chain(request)
        stage = chain.need("regulatory")
        pack, ctx, name = stage.data["pack"], stage.data["ctx"], request.path_params["name"]
        root = chain.root
        if name == "route":
            return reg_t("route.title", lang), pack.route.to_markdown(lang)
        if name == "debris-check":
            return reg_t("debris.title", lang), pack.debris.to_markdown(lang)
        if name == "timeline" and pack.timeline is not None:
            return reg_t("timeline.title", lang), pack.timeline.to_markdown(lang)
        if name == "index":
            return t("reg.index", lang), index_markdown(ctx, pack.results, pack.route, pack.timeline, pack.debris, lang, root)
        for result in pack.results:
            if result.definition.id == name:
                return result.definition.title[lang], filing_markdown(ctx, evaluate(ctx, load_filings(root)[name], lang), lang, root)
        raise NotFound(name)

    def regulatory_doc(self, request: Request) -> Response:
        chain = self.chain(request)
        doc_lang = request.query_params.get("doc_lang") if request.query_params.get("doc_lang") in LANGS else self.lang(request)
        title, text = self._regulatory_text(request, doc_lang)
        return self.render(request, "document.html", chain, "regulatory", title=title, body=Markup(md.to_html(text)), doc_lang=doc_lang, doc=request.path_params["name"],
                           back=f"/m/{quote(chain.entry.key)}/regulatory", base=f"/m/{quote(chain.entry.key)}/regulatory/{quote(request.path_params['name'])}", doc_langs=LANGS, has_yaml=False)

    def regulatory_file(self, request: Request) -> Response:
        lang = request.query_params.get("doc_lang") if request.query_params.get("doc_lang") in LANGS else self.lang(request)
        _, text = self._regulatory_text(request, lang)
        return PlainTextResponse(text, media_type="text/markdown; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{request.path_params["name"]}.{lang}.md"'})

    def spectrum(self, request: Request) -> Response:
        from ..regulatory.i18n import notice
        from ..spectrum.i18n import t as sp_t

        chain = self.chain(request)
        lang = self.lang(request)
        stage = chain.stage("spectrum")
        if stage.error:
            return self.render(request, "stage_error.html", chain, "spectrum", stage=stage)
        run = chain.spectrum_run(request.query_params.get("source"))
        report = run["report"]
        links = []
        for need in report.needs:
            cands = report.candidates[need.link]
            links.append({"link": need.link, "direction": sp_t("search.direction." + need.direction, lang), "services": ", ".join(report.table.service_name(s, lang) for s in need.services),
                          "frequency": need.frequency_mhz, "bandwidth": need.bandwidth_khz, "emission": need.emission, "candidates": len(cands),
                          "fit": sum(1 for c in cands if c.fits), "status": S.UNKNOWN if need.frequency_mhz is None else S.INFO})
        body = md.to_html(report.to_markdown(lang), heading_shift=2)
        return self.render(request, "spectrum.html", chain, "spectrum", stage=stage, run=run, links=links, body=Markup(body), notice=notice(lang), sources=run["sources"])

    # -- 9. flight software -------------------------------------------------------------------------
    def fsw(self, request: Request) -> Response:
        chain = self.chain(request)
        lang = self.lang(request)
        stage = chain.stage("fsw")
        if stage.error:
            return self.render(request, "stage_error.html", chain, "fsw", stage=stage)
        run = chain.fsw_run(lang)
        dictionary = run["dictionary"]["units"]
        counts = {"commands": sum(len(u["commands"]) for u in dictionary.values()), "telemetry": sum(len(u["telemetry"]) for u in dictionary.values())}
        limits = run["fdir"]["limits"]
        empty = sum(1 for r in limits if r.get("low") is None and r.get("high") is None and r.get("action") is None)
        return self.render(request, "fsw.html", chain, "fsw", stage=stage, run=run, units=run["units"], modes=run["modes"], dictionary=dictionary, summary=run["summary"], counts=counts,
                           limits=len(limits), limits_empty=empty, files=[f for f in FSW_FILES if (run["out"] / f).is_file()], xtce=run["xtce"].name)

    def fsw_file(self, request: Request) -> Response:
        chain = self.chain(request)
        run = chain.fsw_run(self.lang(request))
        name = request.path_params["name"]
        if name == "xtce":
            path = run["xtce"]
        elif name in FSW_FILES:
            path = run["out"] / name
        else:
            raise NotFound(name)
        if not path.is_file():
            raise NotFound(name)
        media = "application/xml" if path.suffix == ".xml" else ("text/markdown" if path.suffix == ".md" else "text/yaml")
        return Response(path.read_bytes(), media_type=media + "; charset=utf-8", headers={"Content-Disposition": f'attachment; filename="{path.name}"'})

    # -- 10. findings -------------------------------------------------------------------------------
    def _findings(self, chain: Chain) -> tuple[list[dict], dict[str, int]]:
        groups, counts = [], {s: 0 for s in S.ORDER}
        for stage in chain.stages():
            for r in stage.rows:
                counts[r.status] += 1
            rows = sorted([r for r in stage.rows if r.status in S.OPEN], key=lambda r: S.ORDER.index(r.status))
            groups.append({"stage": stage.name, "status": stage.status, "rows": rows, "closed": sum(1 for r in stage.rows if r.status == S.MEETS),
                           "other": sum(1 for r in stage.rows if r.status in (S.INFO, S.NA)), "href": f"/m/{quote(chain.entry.key)}/{PAGE_OF[stage.name]}"})
        return groups, counts

    def findings(self, request: Request) -> Response:
        chain = self.chain(request)
        groups, counts = self._findings(chain)
        return self.render(request, "findings.html", chain, "findings", groups=groups, counts=counts, total=sum(counts.values()), open_total=sum(counts[s] for s in S.OPEN))

    def findings_file(self, request: Request) -> Response:
        chain = self.chain(request)
        lang = self.lang(request)
        groups, counts = self._findings(chain)
        cell = lambda text: (text or "").replace("|", "/").replace("\n", " ")   # noqa: E731
        lines = [f"# {t('findings.title', lang)}: {chain.entry.name}", "", f"> {t('base.analysis_only', lang)}", "",
                 t("findings.counts_line", lang, **{s: counts[s] for s in S.ORDER}), ""]
        for g in groups:
            lines += [f"## {t('stage.' + g['stage'], lang)}: {t('status.' + g['status'], lang)}", ""]
            if not g["rows"]:
                lines += [t("findings.none_open", lang), ""]
                continue
            lines += [f"| {t('findings.col.check', lang)} | {t('findings.col.result', lang)} | {t('findings.col.number', lang)} | {t('findings.col.next', lang)} |", "|---|---|---|---|"]
            lines += [f"| {cell(r.label[lang])} | {t('status.' + r.status, lang)} | {cell(r.number[lang] if r.number else '')} | {cell(r.next[lang] if r.next else '')} |" for r in g["rows"]]
            lines.append("")
        return PlainTextResponse("\n".join(lines), media_type="text/markdown; charset=utf-8",
                                 headers={"Content-Disposition": f'attachment; filename="{chain.entry.key}.findings.{lang}.md"'})


def chain_mode_name(design, mode_id: str, lang: str) -> str:
    name = (design.modes.get(mode_id) or {}).get("name")
    return local(name, lang) if name else mode_id


__all__ = ["create_app", "Row"]
