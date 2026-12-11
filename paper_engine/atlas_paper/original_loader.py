"""Load the owner's ATLAS functions as they are, without the Streamlit UI.

Executes the original file up to (not including) the first UI line, with a stand-in
`streamlit` module, so the strategy code that runs is the owner's own code.
"""
import sys, types, functools

UI_START_LINE = 12460  # st.title(...) - everything from here is page layout


class _SessionState(dict):
    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError as e:
            raise AttributeError(k) from e

    def __setattr__(self, k, v):
        self[k] = v


def _passthrough_decorator(*dargs, **dkw):
    if dargs and callable(dargs[0]) and not dkw:
        return dargs[0]
    def wrap(fn):
        return fn
    return wrap


def _make_streamlit(session_state):
    st = types.ModuleType("streamlit")
    st.session_state = session_state
    st.cache_data = _passthrough_decorator
    st.cache_resource = _passthrough_decorator
    for name in ("write", "warning", "error", "info", "success", "toast", "markdown", "caption", "rerun", "stop"):
        setattr(st, name, lambda *a, **k: None)
    st.ui_calls = []
    class _Noop:
        def __call__(self, *a, **k): return _Noop()
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def __getattr__(self, k): return _Noop()
        def __iter__(self): return iter(())
        def __bool__(self): return False
    def _missing(name):
        if name.startswith("__"):
            raise AttributeError(name)
        st.ui_calls.append(name)
        return _Noop()
    st.__getattr__ = _missing

    # Widgets: return the session value if the key exists, else the widget's own default,
    # and store it under its key - exactly what Streamlit does on first render.
    def _widget(kind):
        def w(label=None, *args, **kw):
            key = kw.get("key")
            if key is not None and key in session_state:
                return session_state[key]
            if kind in ("selectbox", "radio"):
                opts = list(kw.get("options", args[0] if args else []))
                idx = kw.get("index", 0)
                val = opts[idx] if opts and idx is not None else None
            elif kind == "multiselect":
                val = list(kw.get("default", []) or [])
            elif kind in ("slider", "number_input"):
                if "value" in kw:
                    val = kw["value"]
                elif len(args) >= 3:            # (min, max, value, ...)
                    val = args[2]
                else:
                    val = kw.get("min_value", args[0] if args else 0)
            elif kind in ("checkbox", "toggle"):
                val = kw.get("value", args[0] if args else False)
            elif kind in ("text_input", "text_area"):
                val = kw.get("value", args[0] if args else "")
            elif kind == "button":
                val = False
            else:
                val = kw.get("value")
            if key is not None:
                session_state[key] = val
            return val
        return w
    for k in ("slider", "number_input", "selectbox", "radio", "multiselect", "checkbox", "toggle",
              "text_input", "text_area", "button", "select_slider"):
        setattr(st, k, _widget(k))
    class _Proxy:
        """Stands for st.sidebar, a column, a tab or an expander: usable as a
        context manager and forwards widget calls to the stub module."""
        def __enter__(self): return self
        def __exit__(self, *a): return False
        def __getattr__(self, k): return getattr(st, k)
    st.sidebar = _Proxy()
    def _columns(spec, *a, **k):
        n = spec if isinstance(spec, int) else len(spec)
        return [_Proxy() for _ in range(n)]
    st.columns = _columns
    st.tabs = lambda names, *a, **k: [_Proxy() for _ in names]
    st.expander = lambda *a, **k: _Proxy()
    st.container = lambda *a, **k: _Proxy()
    st.form = lambda *a, **k: _Proxy()
    st.spinner = lambda *a, **k: _Proxy()
    st.empty = lambda *a, **k: _Proxy()
    st.form_submit_button = lambda *a, **k: False
    return st


def load(path, settings, upto=UI_START_LINE):
    state = _SessionState(settings)
    sys.modules["streamlit"] = _make_streamlit(state)
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()[: upto - 1]
    ns = {"__name__": "atlas_original", "__file__": path}
    code = compile("".join(lines), path, "exec")
    exec(code, ns)
    ns["_SESSION_STATE"] = state
    return ns
