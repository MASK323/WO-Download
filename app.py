import concurrent.futures
import json, threading, urllib.request, urllib.error, tkinter as tk
from tkinter import ttk, filedialog, messagebox
import ctypes
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass
import os, pathlib, time
from core.crypto import aes_decrypt
from core.protocol import build_wohome_payload, build_headers, BASE_URL, DISPATCHER_WOHOME
from core.share import parse_share_url, query_share_detail, query_share_files, get_share_download_url

I18N = {
    "zh": {
        "parse_link": "解析链接", "up": "返回上级", "root": "根目录",
        "dl_sel": "下载选中", "dl_all": "下载全部", "_private_list_deprecated": "私有列表",
        "open_folder": "打开目录", "ready": "就绪",
        "path": "路径:", "share_link": "分享链接", "paste": "粘贴", "clear": "清空", "parse": "开始解析",
        "placeholder": "在此粘贴 pan.wo.cn/s/... 分享链接，回车直接解析",
        "accesstoken": "访问令牌", "show": "显示", "save": "保存", "clientId": "客户端ID", "spaceType": "空间类型", "parentId": "父目录",
        "token_tip": "已支持自动登录：点击“去登录”登录后自动获取并保存，无需手动复制",
        "categories": "  分类", "cat_share": "  分享直链", "cat_down": "  下载列表",
        "save_to": "保存至:", "browse": "浏览...",
        "file_list_hint": "文件列表  -  双击文件夹进入  -  选中后下载",
        "col_name": "文件名", "col_id": "编号", "col_size": "大小", "col_type": "类型", "col_progress": "进度",
        "body": "请求体", "send": "发送", "log": "日志", "status_ready": "就绪 - 粘贴分享链接后点击 开始解析",
        "type_folder": "文件夹", "type_file": "文件",
        "msg_paste_valid": "请粘贴有效的 pan.wo.cn/s/... 分享链接",
        "msg_paste_first": "请先粘贴链接", "msg_parse_ok": "解析成功", "msg_parse_fail": "解析失败",
        "msg_parse_share_first": "请先解析分享链接", "msg_already_root": "已在根目录",
        "msg_login_browse": "该操作需登录：请点击“去登录”短信/密码登录，成功后自动获取并保存 token 并重试",
        "msg_no_perm": "无查看权限(130006)-请重新登录或确认分享仍有效",
        "msg_token_expired": "令牌已过期，请重新获取 accesstoken",
        "msg_folder_no_id": "文件夹无编号，无法进入",
        "msg_select_files": "请选择文件，文件夹需进入后选中文件",
        "msg_login_download": "该文件需登录后下载：点击“去登录”自动获取 token 后重试，无需手动复制",
        "msg_folder_error": "选为文件夹时会报错，请进入文件夹后选中文件",
        "msg_login_batch": "批量下载需登录：请先去登录自动获取 token 后重试",
        "msg_no_files": "当前目录无可下载文件",
        "msg_token_saved": "令牌已保存至 token.txt",
        "no_selection": "未选中文件 - 请先列目录",
        "click_get_urls": "请先获取下载链接",
        "no_files_dl": "没有可下载的文件",
        "fill_token": "请先填写令牌",
        "mode": "模式",
        "guest_mode": "游客直下(免登)",
        "auth_mode": "已登录(Token)",
        "login_open": "去登录",
        "auth_guest": "游客模式",
        "auth_ok": "已登录",
        "token_ph": "自动获取（登录后，无需手动粘贴）",
        "login_help": "点击去登录，自动获取",
        "lang": "语言",
        "zh": "中文", "en": "English",
        "login_title": "登录 - 联通云盘",
        "login_sms_tab": "  短信验证码  ",
        "login_pwd_tab": "  密码登录  ",
        "login_import_tab": "  批量导入  ",
        "login_phone": "手机号",
        "login_code": "短信验证码",
        "login_pwd": "密码",
        "login_send": "发送验证码",
        "login_do": "登录",
        "login_tip": "登录后自动保存 token；关闭此窗口则以游客模式继续",
        "login_import_hint": "支持 .txt / .csv，每行: 手机号,密码 或 手机号 空格 密码",
        "login_import_btn": "选择文件并导入",
        "login_importing": "正在批量登录...",
        "login_batch_done": "批量完成：成功 {ok} 个，失败 {fail} 个",
        "dl_progress": "进度",
        "dl_speed": "速度",
        "dl_done": "完成",
        "dl_queue": "下载队列",
    },
    "en": {
        "parse_link": "Parse Link", "up": "Up", "root": "Root",
        "dl_sel": "Download Selected", "dl_all": "Download All", "_private_list_deprecated": "Private List",
        "open_folder": "Open Folder", "ready": "Ready",
        "path": "Path:", "share_link": "Share Link", "paste": "Paste", "clear": "Clear", "parse": "Parse",
        "placeholder": "Paste pan.wo.cn/s/... share link here, press Enter to parse",
        "accesstoken": "Access Token", "show": "Show", "save": "Save", "clientId": "Client ID", "spaceType": "Space Type", "parentId": "Parent ID",
        "token_tip": "Auto login: click Go Login to fetch and save token automatically",
        "categories": "  Categories", "cat_share": "  Share Links", "cat_down": "  Downloads",
        "save_to": "Save to:", "browse": "Browse...",
        "file_list_hint": "File list - double-click folder to enter - select then download",
        "col_name": "Name", "col_id": "ID", "col_size": "Size", "col_type": "Type", "col_progress": "Progress",
        "body": "Body", "send": "Send", "log": "Log", "status_ready": "Ready - paste share link then click Parse",
        "type_folder": "Folder", "type_file": "File",
        "msg_paste_valid": "Please paste a valid pan.wo.cn/s/... link",
        "msg_paste_first": "Please paste link first", "msg_parse_ok": "Parse OK", "msg_parse_fail": "Parse failed",
        "msg_parse_share_first": "Please parse share link first", "msg_already_root": "Already at root",
        "msg_login_browse": "Login required: click Go Login, token will be fetched and saved automatically",
        "msg_no_perm": "No permission (130006) - please re-login or check share is still valid",
        "msg_token_expired": "Token expired, please refresh accesstoken",
        "msg_folder_no_id": "Folder has no ID",
        "msg_select_files": "Select files; enter folder to select its files",
        "msg_login_download": "Login required to download; click Go Login to fetch token automatically",
        "msg_folder_error": "Selecting a folder directly will error; enter it first",
        "msg_login_batch": "Batch download requires login; click Go Login to fetch token",
        "msg_no_files": "No downloadable files in current dir",
        "msg_token_saved": "Token saved to token.txt",
        "no_selection": "No selection - list dir first",
        "click_get_urls": "Get download URLs first",
        "no_files_dl": "No files to download",
        "fill_token": "Please fill token",
        "mode": "Mode",
        "guest_mode": "Guest (no login)",
        "auth_mode": "Logged in (Token)",
        "login_open": "Go Login",
        "auth_guest": "Guest",
        "auth_ok": "Logged in",
        "token_ph": "Auto-fetched after login (leave empty for guest)",
        "login_help": "Click Go Login to auto-fetch",
        "lang": "Language",
        "zh": "zh", "en": "English",
        "login_title": "Login - WO Cloud",
        "login_sms_tab": "  SMS Code  ",
        "login_pwd_tab": "  Password  ",
        "login_import_tab": "  Batch Import  ",
        "login_phone": "Phone",
        "login_code": "SMS Code",
        "login_pwd": "Password",
        "login_send": "Send Code",
        "login_do": "Login",
        "login_tip": "Token auto-saved after login; close to continue as guest",
        "login_import_hint": "Supports .txt / .csv, each line: phone,password or phone space password",
        "login_import_btn": "Choose File & Import",
        "login_importing": "Batch logging in...",
        "login_batch_done": "Batch done: {ok} ok, {fail} failed",
        "dl_progress": "Progress",
        "dl_speed": "Speed",
        "dl_done": "Done",
        "dl_queue": "Queue",
    },
}

METHODS = ["QueryAllFiles","QueryTypeFiles","QueryDirectorys","SearchFile","GetDownloadUrl","GetDownloadUrlV2","GetDownloadUrlV3","GetSearchDirectory"]
DEFAULT_BODIES = {
    "QueryAllFiles": {"parentId":"0","pageNum":1,"pageSize":100,"orderBy":"1","spaceType":"1"},
    "QueryTypeFiles": {"fileType":"0","pageNum":1,"pageSize":100,"orderBy":"1","spaceType":"1"},
    "QueryDirectorys": {"parentId":"0","spaceType":"1"},
    "SearchFile": {"keyword":"","pageNum":1,"pageSize":50,"spaceType":"1"},
    "GetDownloadUrl": {"fidList":[],"spaceType":"1"},
    "GetDownloadUrlV2": {"fidList":[],"spaceType":"1"},
    "GetDownloadUrlV3": {"fidList":[],"spaceType":"1"},
    "GetSearchDirectory": {"keyword":""},
}

def post_wohome(method, body, token, client_id, timeout=20):
    payload = build_wohome_payload(method, body, token, client_id)
    headers = build_headers(token, client_id)
    url = BASE_URL + DISPATCHER_WOHOME
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="ignore")
            j = json.loads(raw)
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="ignore")
        try:
            j = json.loads(raw)
        except Exception:
            raise RuntimeError(f"HTTP {e.code}: {raw[:2000]}")
    except Exception as e:
        raise RuntimeError(str(e))
    rsp = j.get("RSP", j)
    data_field = rsp.get("DATA")
    if isinstance(data_field, str) and data_field:
        try:
            plain = aes_decrypt(data_field, token)
            parsed = json.loads(plain)
            return j, parsed
        except Exception:
            try:
                parsed = json.loads(data_field)
                return j, parsed
            except Exception:
                return j, data_field
    else:
        return j, data_field

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        try:
            self.withdraw()
        except:
            pass

        self.lang = "zh"
        try:
            p = pathlib.Path(__file__).parent / "lang.txt"
            if p.exists():
                v = p.read_text(encoding="utf-8").strip()
                if v in ("zh", "en"):
                    self.lang = v
        except:
            pass
        self.title("沃盘下载器")
        self.geometry("1280x820")
        self.minsize(1080, 680)
        try:
            import pathlib as _pl
            for _ic in [_pl.Path(__file__).parent / "OIP.ico", _pl.Path("OIP.ico")]:
                if _ic.exists():
                    try:
                        self.iconbitmap(str(_ic))
                    except:
                        try:
                            from PIL import Image as _Img, ImageTk as _Itk
                            im = _Img.open(str(_ic)).resize((32,32))
                            self._icon_img = _Itk.PhotoImage(im)
                            self.iconphoto(True, self._icon_img)
                        except: pass
                    break
        except: pass
        self.configure(bg="#F2F4F8")
        try:
            self.option_add("*Font", "{Microsoft YaHei UI} 9")
        except:
            pass
        try:
            import tkinter.font as _tkfont
            for _fn in ("TkDefaultFont", "TkTextFont", "TkHeadingFont", "TkMenuFont"):
                try:
                    f = _tkfont.nametofont(_fn)
                    f.configure(family="Microsoft YaHei UI", size=9)
                except: pass
        except: pass
        try:
            import ctypes as _ct
            try:
                dpi = _ct.windll.user32.GetDpiForWindow(self.winfo_id())
            except Exception:
                try:
                    hdc = _ct.windll.user32.GetDC(0)
                    dpi = _ct.windll.gdi32.GetDeviceCaps(hdc, 88)
                    _ct.windll.user32.ReleaseDC(0, hdc)
                except Exception:
                    dpi = 96
            sc = dpi / 72.0
            sc = max(1.0, min(2.5, round(float(sc), 2)))
            self.tk.call("tk", "scaling", sc)
        except Exception:
            try:
                self.tk.call("tk", "scaling", 1.33)
            except:
                pass
        try:
            self.state("zoomed")
        except:
            pass
        self._init_auth_mode = "auth"  # unified: token presence decides
        self.files_cache=[]
        self._last_urls=[]
        self.share_ctx=None
        self.share_dir_stack=[]
        self.share_dir_ids=[]
        self.mode="share"
        self._placeholder_active=False
        self._body_visible=False
        self._share_loading=False
        self._last_login_popup=0
        self._last_login_code=""
        self._pending_dir_id=None
        self._pending_dir_name=""
        self._build_ui()
        try:
            self.update_idletasks()
        except:
            pass
        try:
            self.deiconify()
        except:
            pass
        try:
            self.state("zoomed")
        except:
            pass
        self._tray_icon = None
        self._tray_thread = None
        self._tray_shown = False
        self._exiting = False
        self._dl_executor = getattr(self, "_dl_executor", None)
        try:
            self.protocol("WM_DELETE_WINDOW", self._app_close)
        except: pass
        try:
            self.bind("<Unmap>", self._on_unmap)
        except: pass
        try:
            pathlib.Path("D:\沃盘下载器\下载").mkdir(parents=True, exist_ok=True)
        except: pass
        try:
            pathlib.Path(self.var_save_dir.get().strip() or 'D:\\沃盘下载器\\下载').mkdir(parents=True, exist_ok=True)
        except: pass
        self._apply_placeholder()
        self.apply_language()
        try:
            self._refresh_auth_status()
            self.var_token.trace_add("write", lambda *a: self._refresh_auth_status())
        except: pass

    def tr(self, key):
        return I18N.get(self.lang, I18N["zh"]).get(key, key)

    def set_lang(self, lang):
        if lang not in ("zh", "en"):
            return
        self.lang = lang
        try:
            pathlib.Path(__file__).parent.joinpath("lang.txt").write_text(lang, encoding="utf-8")
        except:
            pass
        self.apply_language()

    def on_lang_change(self, event=None):
        v = self.var_lang.get()
        if v in ("中文", "简体中文", "zh", "Simplified Chinese"):
            self.set_lang("zh")
        else:
            self.set_lang("en")

    def apply_language(self):
        t = self.tr
        # toolbar labels
        try:
            self.lbl_tb_parse.config(text=t("parse_link"))
            self.lbl_tb_up.config(text=t("up"))
            self.lbl_tb_root.config(text=t("root"))
            self.lbl_tb_dl_sel.config(text=t("dl_sel"))
            self.lbl_tb_dl_all.config(text=t("dl_all"))
            self.lbl_tb_open.config(text=t("open_folder"))
            self.lbl_share_status.config(text=t("ready"))
            self.lbl_path_title.config(text=t("path"))
            self.lbl_share_link.config(text=t("share_link"))
            self.btn_paste.config(text=t("paste"))
            self.btn_clear.config(text=t("clear"))
            self.btn_parse.config(text="  " + t("parse") + "  \u25B6")
            try:
                self.btn_login_open.config(text=t("login_open"))
                self._refresh_auth_status()
            except Exception:
                pass
            self.lbl_token_title.config(text=t("accesstoken"))
            self.btn_show.config(text=t("show"))
            self.btn_save.config(text=t("save"))
            self.lbl_cid_title.config(text=t("clientId"))
            self.lbl_space_title.config(text=t("spaceType"))
            self.lbl_parent_title.config(text=t("parentId"))
            self.lbl_token_tip.config(text=t("token_tip"))
            self.lbl_categories.config(text=t("categories"))
            self.lbl_save_to.config(text=t("save_to"))
            self.btn_browse.config(text=t("browse"))
            self.lbl_file_hint.config(text=t("file_list_hint"))
            self.tree.heading("name", text=t("col_name"))
            self.tree.heading("fid", text=t("col_id"))
            self.tree.heading("size", text=t("col_size"))
            self.tree.heading("type", text=t("col_type"))
            self.btn_toggle_body.config(text=("> " + t("body")) if not self._body_visible else ("v " + t("body")))
            self.btn_send.config(text=t("send"))
            self.lbl_log_title.config(text=t("log"))
            self.btn_log_clear.config(text=t("clear"))
            self.status.set(t("status_ready"))
            # language combobox display
            self.var_lang.set("中文" if self.lang == "zh" else "English")
            # categories list
            self.cat_list.delete(0, tk.END)
            for k in ("cat_share",):
                self.cat_list.insert(tk.END, t(k))
            self.cat_list.selection_set(0 if self.mode == "share" else 1)
            # placeholder
            self._placeholder_active = False
            self.var_share_url.set("")
            self._apply_placeholder()
            # count labels
            self.lbl_count.config(text=f"{len(self.files_cache)}")
        except Exception as e:
            print("apply_language err", e)

    def _build_ui(self):

        style=ttk.Style()

        try:

            style.theme_use("vista")

        except:

            try:

                style.theme_use("clam")

            except:

                pass

        BG_PAGE="#E9EDF5"

        BG_CARD="#FFFFFF"

        BORDER="#C8D2E3"

        BORDER_SOFT="#DFE6F0"

        GREEN="#0AA06E"

        GREEN_H="#0A8F63"

        GREEN_SOFT="#E6F7EE"

        TEXT_MAIN="#0F172A"

        TEXT_SUB="#475569"

        TEXT_MUTED="#64748B"

        self.configure(bg=BG_PAGE)

        style.configure("Treeview", font=("Microsoft YaHei UI", 9), rowheight=32, background="white", fieldbackground="white", borderwidth=0, foreground=TEXT_MAIN)

        style.configure("Treeview.Heading", font=("Microsoft YaHei UI", 9, "bold"), background="#F1F5F9", foreground="#1E293B", relief="flat", borderwidth=1)

        style.map("Treeview", background=[("selected","#D1FAE5")], foreground=[("selected","#065F46")])

        style.configure("TProgressbar", thickness=12, background=GREEN, troughcolor="#E2E8F0", borderwidth=0)

        style.configure("TButton", font=("Microsoft YaHei UI", 9))

        style.configure("TNotebook", background=BG_PAGE, borderwidth=0)

        style.configure("TNotebook.Tab", font=("Microsoft YaHei UI", 9, "bold"), padding=(18,7))

        style.map("TNotebook.Tab", background=[("selected", BG_CARD)], foreground=[("selected", TEXT_MAIN)])

        header = tk.Frame(self, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        header.pack(fill=tk.X, padx=16, pady=(12,10))

        h_left = tk.Frame(header, bg=BG_CARD)

        h_left.pack(side=tk.LEFT, padx=14, pady=10)

        badge = tk.Frame(h_left, bg=GREEN, width=36, height=36)

        badge.pack(side=tk.LEFT)

        badge.pack_propagate(False)

        tk.Label(badge, text="\u25BC", bg=GREEN, fg="white", font=("Segoe UI", 12, "bold")).place(relx=0.5, rely=0.5, anchor="center")

        titles = tk.Frame(h_left, bg=BG_CARD)

        titles.pack(side=tk.LEFT, padx=10)

        tk.Label(titles, text="沃盘下载器", bg=BG_CARD, fg=TEXT_MAIN, font=("Microsoft YaHei UI", 13, "bold")).pack(anchor="w")

        tk.Label(titles, text="WO Downloader  \u00b7  分享直链批量下载", bg=BG_CARD, fg=TEXT_MUTED, font=("Microsoft YaHei UI", 8)).pack(anchor="w")

        # GitHub project & developer links (crisp, opens in browser)
        link_row = tk.Frame(titles, bg=BG_CARD)
        link_row.pack(anchor="w", pady=(3,0))
        def _open_url(url):
            try:
                import webbrowser as _wb
                _wb.open(url)
            except Exception:
                try:
                    import os as _os
                    _os.startfile(url)  # type: ignore[attr-defined]
                except Exception:
                    pass
        def _link(parent, text, url):
            lb = tk.Label(parent, text=text, bg=BG_CARD, fg="#2563EB", font=("Microsoft YaHei UI", 8, "underline"), cursor="hand2")
            lb.pack(side=tk.LEFT)
            lb.bind("<Button-1>", lambda e, u=url: _open_url(u))
            # hover underline already; darken on hover
            lb.bind("<Enter>", lambda e, w=lb: w.configure(fg="#1D4ED8"))
            lb.bind("<Leave>", lambda e, w=lb: w.configure(fg="#2563EB"))
            return lb
        _link(link_row, "GitHub \u00b7 MASK323/WO-Download", "https://github.com/MASK323/WO-Download")
        tk.Label(link_row, text="  \u00b7  ", bg=BG_CARD, fg=TEXT_MUTED, font=("Microsoft YaHei UI", 8)).pack(side=tk.LEFT)
        _link(link_row, "开发者 @MASK323", "https://github.com/MASK323")
        # tooltip-ish: keep header crisp by fixing row height

        h_right = tk.Frame(header, bg=BG_CARD)

        h_right.pack(side=tk.RIGHT, padx=14, pady=8)

        lang_row = tk.Frame(h_right, bg=BG_CARD)

        lang_row.pack(anchor="e")

        tk.Label(lang_row, text=self.tr("lang"), bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8)).pack(side=tk.LEFT, padx=(0,6))

        self.var_lang = tk.StringVar(value="简体中文" if self.lang == "zh" else "English")

        self.cb_lang = ttk.Combobox(lang_row, textvariable=self.var_lang, values=["简体中文", "English"], width=11, state="readonly", font=("Microsoft YaHei UI", 8))

        self.cb_lang.pack(side=tk.LEFT)

        self.cb_lang.bind("<<ComboboxSelected>>", self.on_lang_change)

        status_row = tk.Frame(h_right, bg=BG_CARD)

        status_row.pack(anchor="e", pady=(6,0))

        self.lbl_share_status = tk.Label(status_row, text=self.tr("ready"), bg=GREEN_SOFT, fg=GREEN, font=("Microsoft YaHei UI", 8, "bold"), padx=8, pady=2)

        self.lbl_share_status.pack(side=tk.LEFT, padx=(0,6))

        crumbs = tk.Frame(status_row, bg=BG_CARD)

        crumbs.pack(side=tk.LEFT)

        self.lbl_path_title = tk.Label(crumbs, text=self.tr("path"), bg=BG_CARD, fg=TEXT_MUTED, font=("Microsoft YaHei UI", 8))

        self.lbl_path_title.pack(side=tk.LEFT)

        self.var_crumb=tk.StringVar(value="All Files")

        tk.Label(crumbs, textvariable=self.var_crumb, bg=BG_CARD, fg="#2563EB", font=("Microsoft YaHei UI", 8, "bold")).pack(side=tk.LEFT, padx=4)

        share_card = tk.Frame(self, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        share_card.pack(fill=tk.X, padx=16, pady=(0,10))

        card_head = tk.Frame(share_card, bg=BG_CARD)

        card_head.pack(fill=tk.X, padx=14, pady=(10,2))

        self.lbl_share_link = tk.Label(card_head, text=self.tr("share_link"), bg=BG_CARD, fg=TEXT_MAIN, font=("Microsoft YaHei UI", 9, "bold"))

        self.lbl_share_link.pack(side=tk.LEFT)

        tk.Label(card_head, text="pan.wo.cn/s/...", bg=BG_CARD, fg=TEXT_MUTED, font=("Microsoft YaHei UI", 8)).pack(side=tk.LEFT, padx=8)

        url_row = tk.Frame(share_card, bg=BG_CARD)

        url_row.pack(fill=tk.X, padx=14, pady=(4,12))

        entry_wrap = tk.Frame(url_row, bg="white", highlightbackground=BORDER, highlightthickness=1)

        entry_wrap.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=1)

        self.var_share_url=tk.StringVar()

        self.ent_share=tk.Entry(entry_wrap, textvariable=self.var_share_url, font=("Microsoft YaHei UI", 10), bg="white", fg="#1E293B", relief="flat", highlightthickness=0, insertbackground="#1E293B")

        self.ent_share.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=8, ipady=2)

        self.ent_share.bind("<FocusIn>", lambda e: self._clear_placeholder())

        self.ent_share.bind("<FocusOut>", lambda e: self._apply_placeholder() if not self.var_share_url.get().strip() else None)

        self.ent_share.bind("<Return>", lambda e: threading.Thread(target=self.do_parse_share, daemon=True).start())

        self.btn_paste = tk.Button(url_row, text=self.tr("paste"), command=self._paste_url, bg=BG_CARD, fg="#2563EB", font=("Microsoft YaHei UI", 9), relief="flat", bd=0, cursor="hand2", padx=10)

        self.btn_paste.pack(side=tk.LEFT, padx=6)

        self.btn_clear = tk.Button(url_row, text=self.tr("clear"), command=self._clear_url, bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 9), relief="flat", bd=0, cursor="hand2", padx=6)

        self.btn_clear.pack(side=tk.LEFT, padx=4)

        self.btn_parse = tk.Button(url_row, text="  " + self.tr("parse") + "  \u25B6", command=lambda: threading.Thread(target=self.do_parse_share, daemon=True).start(), bg=GREEN, fg="white", font=("Microsoft YaHei UI", 9, "bold"), relief="flat", bd=0, padx=16, pady=6, cursor="hand2", activebackground=GREEN_H, activeforeground="white")

        self.btn_parse.pack(side=tk.LEFT, padx=(8,0))

        token_card = tk.Frame(self, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        token_card.pack(fill=tk.X, padx=16, pady=(0,10))

        t_top = tk.Frame(token_card, bg=BG_CARD)

        t_top.pack(fill=tk.X, padx=14, pady=(10,4))

        self.var_auth_mode = tk.StringVar(value="auth")

        self.lbl_token_title = tk.Label(t_top, text=self.tr("accesstoken"), bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8, "bold"))

        self.lbl_token_title.pack(side=tk.LEFT, padx=(0,6))

        self.var_token=tk.StringVar()

        for _pp in [pathlib.Path(__file__).parent/"token.txt", pathlib.Path(__file__).parent.parent/"token.txt"]:

            try:

                if _pp.exists():

                    v=_pp.read_text(encoding="utf-8").strip()

                    if v:

                        self.var_token.set(v); break

            except: pass

        try:

            import sys as _sys

            exe_dir = pathlib.Path(_sys.executable).parent

            for _pp in [exe_dir/"token.txt", exe_dir/"_internal"/"token.txt"]:

                if _pp.exists():

                    v=_pp.read_text(encoding="utf-8").strip()

                    if v and not self.var_token.get().strip():

                        self.var_token.set(v)

        except: pass

        token_entry_wrap = tk.Frame(t_top, bg="white", highlightbackground=BORDER, highlightthickness=1)

        token_entry_wrap.pack(side=tk.LEFT, padx=6)

        self.ent_token=tk.Entry(token_entry_wrap, textvariable=self.var_token, width=40, show="*", font=("Consolas", 9), bg="white", relief="flat", bd=0, highlightthickness=0, fg=TEXT_MAIN, disabledbackground="#F8FAFC")

        self.ent_token.pack(side=tk.LEFT, padx=8, pady=5, ipady=1)

        self.btn_show = tk.Button(t_top, text=self.tr("show"), command=self._toggle_token, bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8), relief="flat", bd=0, cursor="hand2")

        self.btn_show.pack(side=tk.LEFT, padx=4)

        self.btn_save = tk.Button(t_top, text=self.tr("save"), command=self.save_token, bg="white", fg=TEXT_MAIN, font=("Microsoft YaHei UI", 8), relief="solid", bd=1, padx=10, highlightbackground=BORDER)

        self.btn_save.pack(side=tk.LEFT, padx=4)

        self.lbl_auth_status = tk.Label(t_top, text="", bg=BG_CARD, font=("Microsoft YaHei UI", 8, "bold"))

        self.lbl_auth_status.pack(side=tk.LEFT, padx=8)

        self.btn_login_open = tk.Button(t_top, text=self.tr("login_open"), command=self._open_login_page, bg=GREEN, fg="white", font=("Microsoft YaHei UI", 8, "bold"), relief="flat", bd=0, padx=12, pady=3, cursor="hand2", activebackground=GREEN_H)

        self.btn_login_open.pack(side=tk.LEFT, padx=4)

        t_bottom = tk.Frame(token_card, bg=BG_CARD)

        t_bottom.pack(fill=tk.X, padx=14, pady=(2,10))

        self.lbl_cid_title = tk.Label(t_bottom, text=self.tr("clientId"), bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8))

        self.lbl_cid_title.pack(side=tk.LEFT, padx=(0,4))

        self.var_cid=tk.StringVar(value="1001000001")

        cid_w = tk.Frame(t_bottom, bg="white", highlightbackground=BORDER, highlightthickness=1)

        cid_w.pack(side=tk.LEFT, padx=2)

        tk.Entry(cid_w, textvariable=self.var_cid, width=12, font=("Consolas", 8), bg="white", relief="flat", bd=0).pack(padx=6, pady=3)

        self.lbl_space_title = tk.Label(t_bottom, text=self.tr("spaceType"), bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8))

        self.lbl_space_title.pack(side=tk.LEFT, padx=(8,4))

        self.var_space=tk.StringVar(value="1")

        sp_w = tk.Frame(t_bottom, bg="white", highlightbackground=BORDER, highlightthickness=1)

        sp_w.pack(side=tk.LEFT, padx=2)

        tk.Entry(sp_w, textvariable=self.var_space, width=5, font=("Consolas", 8), bg="white", relief="flat", bd=0).pack(padx=6, pady=3)

        self.lbl_parent_title = tk.Label(t_bottom, text=self.tr("parentId"), bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8))

        self.lbl_parent_title.pack(side=tk.LEFT, padx=(8,4))

        self.var_parent=tk.StringVar(value="0")

        pa_w = tk.Frame(t_bottom, bg="white", highlightbackground=BORDER, highlightthickness=1)

        pa_w.pack(side=tk.LEFT, padx=2)

        tk.Entry(pa_w, textvariable=self.var_parent, width=10, font=("Consolas", 8), bg="white", relief="flat", bd=0).pack(padx=6, pady=3)

        self.lbl_token_tip = tk.Label(t_bottom, text=self.tr("token_tip"), bg=BG_CARD, fg=TEXT_MUTED, font=("Microsoft YaHei UI", 7))

        self.lbl_token_tip.pack(side=tk.LEFT, padx=10)

        toolbar = tk.Frame(self, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        toolbar.pack(fill=tk.X, padx=16, pady=(0,10))

        tb_left = tk.Frame(toolbar, bg=BG_CARD)

        tb_left.pack(side=tk.LEFT, padx=10, pady=8)

        def tool_btn(parent, icon, text_key, cmd, accent=False):

            b = tk.Button(parent, text=icon+"  "+self.tr(text_key), command=cmd, font=("Microsoft YaHei UI", 9, "bold" if accent else "normal"), bg=GREEN if accent else "white", fg="white" if accent else TEXT_MAIN, relief="flat" if accent else "solid", bd=0 if accent else 1, padx=12, pady=5, cursor="hand2", activebackground=GREEN_H if accent else "#F8FAFC", highlightbackground=BORDER if not accent else GREEN)

            b.pack(side=tk.LEFT, padx=5)

            lbl = tk.Label(parent, text="", bg=BG_CARD)

            return b, lbl

        _, self.lbl_tb_parse = tool_btn(tb_left, "\u25B6", "parse_link", lambda: threading.Thread(target=self.do_parse_share, daemon=True).start(), accent=True)

        _, self.lbl_tb_up = tool_btn(tb_left, "\u21A9", "up", self.do_share_up)

        _, self.lbl_tb_root = tool_btn(tb_left, "\u2302", "root", lambda: threading.Thread(target=self.do_share_root, daemon=True).start())

        tk.Frame(tb_left, bg=BORDER, width=1, height=28).pack(side=tk.LEFT, padx=8, fill=tk.Y, pady=2)

        _, self.lbl_tb_dl_sel = tool_btn(tb_left, "\u2B73", "dl_sel", lambda: threading.Thread(target=self.do_share_download_selected, daemon=True).start())

        _, self.lbl_tb_dl_all = tool_btn(tb_left, "\u2B73\u2B73", "dl_all", lambda: threading.Thread(target=self.do_share_download_all, daemon=True).start())

        tk.Frame(tb_left, bg=BORDER, width=1, height=28).pack(side=tk.LEFT, padx=8, fill=tk.Y, pady=2)

        self.lbl_tb_private = None

        _, self.lbl_tb_open = tool_btn(tb_left, "\U0001F4C2", "open_folder", self._open_save_dir)

        # 垂直可拖拽局: 上为文件区，下为日志/下载(可上拉展开)

        # 垂直可拖拽局 - frame版，无PanedWindow卡顿
        vpan_wrap = tk.Frame(self, bg=BG_PAGE)
        vpan_wrap.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0,10))
        top_holder = tk.Frame(vpan_wrap, bg=BG_PAGE)
        top_holder.pack(fill=tk.BOTH, expand=True, side=tk.TOP)
        main = tk.PanedWindow(top_holder, orient=tk.HORIZONTAL, bg=BG_PAGE, sashwidth=8, sashrelief="flat")
        main.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(main, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        main.add(left, minsize=220, width=240)

        self.lbl_categories = tk.Label(left, text=self.tr("categories"), bg="#F8FAFC", fg=TEXT_MAIN, font=("Microsoft YaHei UI", 9, "bold"), anchor="w", padx=12, pady=8)

        self.lbl_categories.pack(fill=tk.X)

        self.cat_list = tk.Listbox(left, bg=BG_CARD, fg=TEXT_MAIN, font=("Microsoft YaHei UI", 9), relief="flat", highlightthickness=0, selectbackground=GREEN_SOFT, selectforeground="#065F46", activestyle="none", bd=0)

        for k in ("cat_share",):

            self.cat_list.insert(tk.END, self.tr(k))

        self.cat_list.selection_set(0)

        self.cat_list.bind("<<ListboxSelect>>", self._on_cat_select)

        self.lbl_left_info = tk.Label(left, text="0", bg=BG_CARD, fg=TEXT_MUTED, font=("Microsoft YaHei UI", 8), anchor="w", padx=12, pady=6)

        self.var_save_dir=tk.StringVar(value='D:\\沃盘下载器\\下载')

        try:

            _thr_file = pathlib.Path(__file__).parent / "dl_threads.txt"

            _thr_val = int(_thr_file.read_text(encoding="utf-8").strip()) if _thr_file.exists() else 3

        except:

            _thr_val = 3

        _thr_val = max(1, min(10, _thr_val))

        self.var_dl_threads = tk.StringVar(value=str(_thr_val))

        self._dl_paused = False

        self._dl_pause_evt = __import__("threading").Event()

        self._dl_pause_evt.set()

        self._dl_executor = None

        save_row = tk.Frame(left, bg="#F8FAFC", highlightbackground=BORDER_SOFT, highlightthickness=1)
        save_row.pack(fill=tk.X, padx=8, pady=8, side=tk.BOTTOM)

        self.lbl_left_info.pack(fill=tk.X, side=tk.BOTTOM)

        self.cat_list.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

        self.lbl_save_to = tk.Label(save_row, text=self.tr("save_to"), bg="#F8FAFC", fg=TEXT_SUB, font=("Microsoft YaHei UI", 8, "bold"))

        self.lbl_save_to.pack(anchor="w", padx=8, pady=(8,0))

        tk.Label(save_row, textvariable=self.var_save_dir, bg="#F8FAFC", fg="#2563EB", font=("Microsoft YaHei UI", 7), wraplength=190, justify="left").pack(anchor="w", padx=8, pady=2)

        self.btn_browse = tk.Button(save_row, text=self.tr("browse"), command=self.choose_dir, bg=BG_CARD, fg=TEXT_MAIN, font=("Microsoft YaHei UI", 8), relief="solid", bd=1, padx=12, highlightbackground=BORDER)

        self.btn_browse.pack(anchor="w", padx=8, pady=(4,8))

        center = tk.Frame(main, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        main.add(center)

        header2 = tk.Frame(center, bg="#F8FAFC", height=30)

        header2.pack(fill=tk.X)

        header2.pack_propagate(False)

        self.lbl_file_hint = tk.Label(header2, text=self.tr("file_list_hint"), bg="#F8FAFC", fg=TEXT_SUB, font=("Microsoft YaHei UI", 8), anchor="w", padx=12)

        self.lbl_file_hint.pack(side=tk.LEFT, fill=tk.Y)

        self.lbl_count = tk.Label(header2, text="0", bg="#F8FAFC", fg=GREEN, font=("Microsoft YaHei UI", 9, "bold"))

        self.lbl_count.pack(side=tk.RIGHT, padx=12)

        tree_wrap = tk.Frame(center, bg="white")

        tree_wrap.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        cols=("name","fid","size","type","progress","chk")

        self.tree=ttk.Treeview(tree_wrap, columns=cols, show="headings", selectmode="extended", height=18)

        self.tree.heading("name", text=self.tr("col_name"))

        self.tree.heading("fid", text=self.tr("col_id"))

        self.tree.heading("size", text=self.tr("col_size"))

        self.tree.heading("type", text=self.tr("col_type"))

        self.tree.heading("progress", text=self.tr("col_progress"))

        self.tree.heading("chk", text="\u2611")

        self.tree.column("name", width=380, minwidth=220)

        self.tree.column("fid", width=140, minwidth=100)

        self.tree.column("size", width=110, minwidth=80, anchor="e")

        self.tree.column("type", width=90, minwidth=70, anchor="center")

        self.tree.column("progress", width=110, minwidth=80, anchor="center")

        self.tree.column("chk", width=42, minwidth=36, anchor="center", stretch=False)

        self.tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        vs=ttk.Scrollbar(tree_wrap, orient=tk.VERTICAL, command=self.tree.yview)

        vs.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.configure(yscrollcommand=vs.set)

        self.tree.bind("<Double-1>", self.on_tree_double)

        self.tree.bind("<<TreeviewSelect>>", lambda e: self._update_selection_status())

        self.tree.bind("<Control-a>", lambda e: self._select_all_files())

        self.tree.bind("<Control-A>", lambda e: self._select_all_files())

        self.tree.bind("<Button-1>", self._on_tree_click, add=True)

        self.tree.bind("<Button-3>", self._on_tree_right_click)

        self.tree.tag_configure("odd", background="#F9FAFB")

        self.tree.tag_configure("even", background="white")

        try:

            self.tree.tag_configure("downloading", background="#E8F5E9")

            self.tree.tag_configure("done", background="#C8E6C9")

        except:

            pass

        self._checked_iids = set()

        self._checked_fids = set()

        self.tree_menu = tk.Menu(self, tearoff=0)

        self.tree_menu.add_command(label="\u25B6 \u8FDB\u5165\u6587\u4EF6\u5939", command=self._ctx_enter_folder)

        self.tree_menu.add_command(label="\u2B73 \u4E0B\u8F7D\u9009\u4E2D ("+self.tr("dl_sel")+")", command=lambda: threading.Thread(target=self.do_share_download_selected, daemon=True).start())

        self.tree_menu.add_command(label="\u2B73\u2B73 \u4E0B\u8F7D\u5168\u90E8 ("+self.tr("dl_all")+")", command=lambda: threading.Thread(target=self.do_share_download_all, daemon=True).start())

        self.tree_menu.add_separator()

        self.tree_menu.add_command(label="\u2611 \u5168\u9009", command=self._select_all_files)

        self.tree_menu.add_command(label="\u2610 \u53D6\u6D88\u5168\u9009", command=self._clear_all_checks)

        self.tree_menu.add_command(label="\u2714 \u9009\u4E2D\u5DF2\u52FE\u9009", command=self._select_checked)

        self.tree_menu.add_separator()

        self.tree_menu.add_command(label="\U0001F4CB \u590D\u5236\u6587\u4EF6\u540D", command=self._ctx_copy_name)

        self.tree_menu.add_command(label="\U0001F194 \u590D\u5236ID", command=self._ctx_copy_id)

        self.tree_menu.add_command(label="\U0001F4C2 \u6253\u5F00\u4FDD\u5B58\u76EE\u5F55", command=self._open_save_dir)

        detail = tk.Frame(center, bg="#FBFBFB", highlightbackground=BORDER_SOFT, highlightthickness=1)

        detail.pack(fill=tk.X, padx=0, pady=0)

        det_top = tk.Frame(detail, bg="#FBFBFB")

        det_top.pack(fill=tk.X, padx=8, pady=4)

        tk.Label(det_top, text="API", bg="#FBFBFB", fg=TEXT_SUB, font=("Microsoft YaHei UI", 8, "bold")).pack(side=tk.LEFT)

        self.var_method=tk.StringVar(value="QueryAllFiles")

        cb=ttk.Combobox(det_top, textvariable=self.var_method, values=METHODS, width=18, state="readonly", font=("Microsoft YaHei UI", 8))

        cb.pack(side=tk.LEFT, padx=8)

        cb.bind("<<ComboboxSelected>>", lambda e: self.on_method_change())

        self.btn_toggle_body = tk.Button(det_top, text="> " + self.tr("body"), command=self._toggle_body, bg="#FBFBFB", fg=TEXT_MAIN, font=("Microsoft YaHei UI", 8), relief="flat", bd=0, cursor="hand2")

        self.btn_toggle_body.pack(side=tk.LEFT, padx=8)

        self.btn_send = tk.Button(det_top, text=self.tr("send"), command=lambda: threading.Thread(target=self.do_send, daemon=True).start(), bg="white", fg=TEXT_MAIN, font=("Microsoft YaHei UI", 8), relief="solid", bd=1, padx=10)

        self.btn_send.pack(side=tk.LEFT, padx=4)

        self.body_frame = tk.Frame(detail, bg="#FBFBFB")

        self.txt_body=tk.Text(self.body_frame, height=7, wrap=tk.NONE, font=("Consolas", 8), bg="white", fg=TEXT_MAIN, relief="solid", bd=1, padx=6, pady=4)

        self.txt_body.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0,8))

        self.txt_body.insert("1.0", json.dumps(DEFAULT_BODIES["QueryAllFiles"], ensure_ascii=False, indent=2))

        bottom = tk.Frame(vpan_wrap, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1, height=320)
        bottom.pack(fill=tk.X, side=tk.BOTTOM)
        bottom.pack_propagate(False)
        self._bottom = bottom
        self._vpan_wrap = vpan_wrap
        self._top_holder = top_holder
        # fix: repack so bottom (log/dl) always visible
        try:
            top_holder.pack_forget(); bottom.pack_forget()
            bottom.pack(fill=tk.X, side=tk.BOTTOM)
            top_holder.pack(fill=tk.BOTH, expand=True, side=tk.TOP)
            bottom.lift()
        except: pass

        grip = tk.Frame(bottom, bg="#E6E8EF", height=14, cursor="sb_v_double_arrow")

        grip.pack(fill=tk.X, side=tk.TOP)

        tk.Label(grip, text="—  拖动上拉展开  —", bg="#E6E8EF", fg="#94A3B8", font=("Microsoft YaHei UI", 7)).pack(pady=1)

        # -- grip drag: direct bottom height (silky, no global bind, no wrap_h poll) --
        grip._y0 = 0
        grip._h0 = 320
        grip._max_h = 520
        grip._dragging = False
        def _grip_start(e):
            grip._dragging = True
            grip._y0 = e.y_root
            try:
                grip._h0 = bottom.winfo_height()
                if grip._h0 < 40:
                    grip._h0 = 320
            except:
                grip._h0 = 320
            try:
                wh = self.winfo_height()
                grip._max_h = wh - 380 if wh > 500 else 420
                if grip._max_h < 80:
                    grip._max_h = 420
            except:
                grip._max_h = 420
            try:
                grip.grab_set()
            except:
                pass
            return "break"
        def _grip_drag(e):
            if not getattr(grip, "_dragging", False):
                return "break"
            dy = e.y_root - grip._y0
            new_h = grip._h0 - dy
            if new_h < 80:
                new_h = 80
            mx = getattr(grip, "_max_h", 420)
            if new_h > mx:
                new_h = mx
            bottom.configure(height=int(new_h))
            return "break"
        def _grip_toggle(e=None):
            try:
                cur = bottom.winfo_height()
                mx = getattr(grip, "_max_h", 420)
                tgt = 110 if cur > 160 else min(360, mx)
                bottom.configure(height=int(tgt))
            except:
                pass
        def _grip_end(e=None):
            grip._dragging = False
            try:
                grip.grab_release()
            except:
                pass
            return "break"
        grip.bind("<Button-1>", _grip_start)
        grip.bind("<B1-Motion>", _grip_drag)
        grip.bind("<ButtonRelease-1>", _grip_end)
        grip.bind("<Double-Button-1>", _grip_toggle)
        for _c in grip.winfo_children():
            _c.bind("<Button-1>", _grip_start)
            _c.bind("<B1-Motion>", _grip_drag)
            _c.bind("<ButtonRelease-1>", _grip_end)
            _c.bind("<Double-Button-1>", _grip_toggle)

        self.nb_bottom = ttk.Notebook(bottom)

        self.nb_bottom.pack(fill=tk.BOTH, expand=True, padx=4, pady=(2,4))

        log_tab = tk.Frame(self.nb_bottom, bg=BG_CARD)

        self.nb_bottom.add(log_tab, text=self.tr("log"))

        log_head = tk.Frame(log_tab, bg=BG_PAGE)

        log_head.pack(fill=tk.X, padx=8, pady=4)

        self.lbl_log_title = tk.Label(log_head, text=self.tr("log"), bg=BG_PAGE, fg=TEXT_MAIN, font=("Microsoft YaHei UI", 8, "bold"))

        self.lbl_log_title.pack(side=tk.LEFT)

        self.btn_log_clear = tk.Button(log_head, text=self.tr("clear"), command=lambda: self.txt_log.delete("1.0", tk.END), bg=BG_PAGE, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8), relief="flat", bd=0, cursor="hand2")

        self.btn_log_clear.pack(side=tk.RIGHT)

        self.txt_log=tk.Text(log_tab, height=8, wrap=tk.WORD, font=("Consolas", 9), bg="#0F172A", fg="#E2E8F0", relief="flat", padx=10, pady=8, insertbackground="white")

        self.txt_log.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        dl_tab = tk.Frame(self.nb_bottom, bg=BG_CARD)

        self.nb_bottom.add(dl_tab, text=self.tr("cat_down"))

        dl_head = tk.Frame(dl_tab, bg="#F8FAFC", height=30)

        dl_head.pack(fill=tk.X, pady=1)

        dl_head.pack_propagate(False)

        self.lbl_dl_queue_title = tk.Label(dl_head, text=self.tr("cat_down"), bg="#F8FAFC", fg=TEXT_MAIN, font=("Microsoft YaHei UI", 8, "bold"), anchor="w", padx=10)

        self.lbl_dl_queue_title.pack(side=tk.LEFT, fill=tk.Y)

        self.lbl_dl_count = tk.Label(dl_head, text="0", bg="#F8FAFC", fg=GREEN, font=("Microsoft YaHei UI", 8, "bold"))

        self.lbl_dl_count.pack(side=tk.RIGHT, padx=10)

        tk.Button(dl_head, text=self.tr("clear"), command=lambda: self._dl_clear_done(), bg="#F8FAFC", fg=TEXT_SUB, font=("Microsoft YaHei UI", 8), relief="flat", bd=0, cursor="hand2").pack(side=tk.RIGHT, padx=6)

        tk.Button(dl_head, text=self.tr("open_folder"), command=self._open_save_dir, bg="#F8FAFC", fg=GREEN, font=("Microsoft YaHei UI", 8), relief="flat", bd=0, cursor="hand2").pack(side=tk.RIGHT, padx=6)

        tk.Label(dl_head, text="\u5E76\u53D1 ", bg="#F8FAFC", fg=TEXT_SUB, font=("Microsoft YaHei UI", 8)).pack(side=tk.RIGHT, padx=(8,0))

        self.btn_pause = tk.Button(dl_head, text="\u6682\u505c", command=self._toggle_pause, bg="#FFF7ED", fg="#C2410C", font=("Microsoft YaHei UI", 8), relief="solid", bd=1, padx=8)

        self.btn_pause.pack(side=tk.RIGHT, padx=4)

        self.spin_threads = tk.Spinbox(dl_head, from_=1, to=10, width=3, textvariable=self.var_dl_threads, font=("Microsoft YaHei UI", 8), relief="solid", bd=1, command=self._save_dl_threads, wrap=False, justify="center")

        self.spin_threads.pack(side=tk.RIGHT)

        self.spin_threads.bind("<FocusOut>", lambda e: self._save_dl_threads())

        self.spin_threads.bind("<Return>", lambda e: self._save_dl_threads())

        dl_wrap = tk.Frame(dl_tab, bg="white")

        dl_wrap.pack(fill=tk.BOTH, expand=True)

        dl_cols = ("name", "progress", "size", "status", "action")

        self.dl_tree = ttk.Treeview(dl_wrap, columns=dl_cols, show="headings", height=7, selectmode="extended")

        self.dl_tree.heading("name", text=self.tr("col_name"))

        self.dl_tree.heading("progress", text=self.tr("col_progress"))

        self.dl_tree.heading("size", text=self.tr("col_size"))

        self.dl_tree.heading("status", text="Status")

        self.dl_tree.heading("action", text="\u64CD\u4F5C")

        self.dl_tree.column("name", width=340, minwidth=180)

        self.dl_tree.column("progress", width=120, anchor="center")

        self.dl_tree.column("size", width=100, anchor="e")

        self.dl_tree.column("status", width=100, anchor="center")

        self.dl_tree.column("action", width=88, anchor="center", stretch=False)

        self.dl_tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        vs2 = ttk.Scrollbar(dl_wrap, orient=tk.VERTICAL, command=self.dl_tree.yview)

        vs2.pack(side=tk.RIGHT, fill=tk.Y)

        self.dl_tree.configure(yscrollcommand=vs2.set)

        self.download_queue = []

        self._dl_map = {}

        self._dl_events = {}

        self._dl_status = {}

        try:

            self.dl_tree.bind("<Button-1>", self._on_dl_click, add=True)

            self.dl_tree.bind("<Double-1>", self._on_dl_double, add=True)

        except: pass

        try:

            self.dl_menu = __import__("tkinter").Menu(self, tearoff=0)

            self.dl_menu.add_command(label="\u6682\u505c/\u7EE7\u7EED", command=self._dl_ctx_toggle)

            self.dl_menu.add_command(label="\u6253\u5F00\u6240\u5728\u76EE\u5F55", command=self._open_save_dir)

            self.dl_menu.add_command(label="\u590D\u5236\u6587\u4EF6\u540D", command=self._dl_ctx_copy_name)

            self.dl_menu.add_command(label="\u6E05\u9664\u5DF2\u5B8C\u6210", command=self._dl_clear_done)

            self.dl_tree.bind("<Button-3>", self._on_dl_right, add=True)

        except: pass

        prog_row = tk.Frame(self, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)

        prog_row.pack(fill=tk.X, padx=16, pady=(0,12))

        prog_card = tk.Frame(prog_row, bg=BG_CARD)

        prog_card.pack(fill=tk.X, padx=12, pady=8)

        self.progress=ttk.Progressbar(prog_card, mode="determinate")

        self.progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0,10), pady=2)

        self.status=tk.StringVar(value=self.tr("status_ready"))

        tk.Label(prog_card, textvariable=self.status, bg=BG_CARD, fg=TEXT_SUB, font=("Microsoft YaHei UI", 8), anchor="w").pack(side=tk.LEFT, padx=4)


    def _apply_placeholder(self):
        ph = self.tr("placeholder")
        if not self.var_share_url.get().strip():
            self.ent_share.delete(0, tk.END)
            self.ent_share.insert(0, ph)
            self.ent_share.config(fg="#9AA0A6")
            self._placeholder_active=True

    def _clear_placeholder(self):
        if self._placeholder_active:
            self.ent_share.delete(0, tk.END)
            self.ent_share.config(fg="#222222")
            self._placeholder_active=False

    def _paste_url(self):
        try:
            s = self.clipboard_get()
            self._clear_placeholder()
            self.var_share_url.set(s.strip())
            self.ent_share.config(fg="#222222")
            self._placeholder_active=False
        except:
            pass

    def _clear_url(self):
        self.var_share_url.set("")
        self._apply_placeholder()

    def _toggle_token(self):
        self.ent_token.config(show="" if self.ent_token.cget("show")=="*" else "*")

    def _on_auth_mode_change(self):
        # compat stub: unified mode keeps token entry always enabled
        try:
            self.ent_token.config(state="normal")
        except: pass
        try: self.btn_save.config(state="normal")
        except: pass
        try: self.btn_show.config(state="normal")
        except: pass
        self._refresh_auth_status()

    def _refresh_auth_status(self):
        try:
            has=self.var_token.get().strip() if hasattr(self, "var_token") else ""
            if has:
                self.lbl_auth_status.config(text="● "+self.tr("auth_ok"), fg="#0AA06E")
            else:
                self.lbl_auth_status.config(text="○ "+self.tr("auth_guest"), fg="#888")
        except Exception:
            pass

    def _maybe_show_login(self, code=""):
        # throttle: at most once per 6s, dedup same code, don't stack dialogs
        try:
            import time as _tm
            now=_tm.time()
            if hasattr(self, "_last_login_popup") and now - self._last_login_popup < 6:
                return
            if getattr(self, "_last_login_code", "") == str(code) and now - getattr(self, "_last_login_popup", 0) < 20:
                return
            # if dialog already open, skip
            for w in self.winfo_children():
                if w.winfo_class()=="Toplevel":
                    return
            # also check any Toplevel with LoginDialog title
            for w in self.winfo_children():
                try:
                    if "Login" in str(w.title()):
                        return
                except: pass
            self._last_login_popup=now
            self._last_login_code=str(code)
            self.after(600, lambda: LoginDialog(self))
        except Exception:
            try: self.after(600, lambda: LoginDialog(self))
            except: pass

    def _get_token(self):
        try:
            return self.var_token.get().strip()
        except: return ''

    def _open_login_page(self):
        try:
            LoginDialog(self)
        except Exception as e:
            self.log(f"login dialog error: {e}")
            import traceback; traceback.print_exc()

    def _open_save_dir(self):
        p=self.var_save_dir.get().strip()
        if p and pathlib.Path(p).exists():
            try:
                os.startfile(p)
            except:
                messagebox.showinfo("Folder", p)

    def _toggle_body(self):
        if self._body_visible:
            self.body_frame.pack_forget()
            self.btn_toggle_body.config(text="> " + self.tr("body"))
            self._body_visible=False
        else:
            self.body_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
            self.btn_toggle_body.config(text="v " + self.tr("body"))
            self._body_visible=True

    def _on_cat_select(self, e=None):
        idx = self.cat_list.curselection()
        if not idx:
            return
        i=idx[0]
        if i==0:
            self.mode="share"
            # show file browser, switch bottom notebook to log
            try:
                if hasattr(self, 'nb_bottom'): self.nb_bottom.select(0)
            except: pass
        elif i==1:
            try:
                if hasattr(self, 'nb_bottom'): self.nb_bottom.select(1)
            except: pass

    def _update_selection_status(self):
        n=len(self.tree.selection())
        if n:
            self.lbl_count.config(text=f"{n} / {len(self.files_cache)}")

    def _update_crumb(self):
        try:
            self.var_crumb.set("/".join(x["name"] for x in self.share_dir_stack))
        except Exception:
            pass

    def save_token(self):
        txt=self.var_token.get().strip()
        for _pp in [pathlib.Path(__file__).parent/"token.txt", pathlib.Path(r"E:\联通云盘\token.txt"), pathlib.Path(r"E:\联通云盘\wo_downloader\token.txt")]:
            try: _pp.write_text(txt, encoding="utf-8")
            except: pass
        try:
            import sys as _sys
            exe_dir=pathlib.Path(_sys.executable).parent
            for _pp in [exe_dir/"token.txt", exe_dir/"_internal"/"token.txt"]:
                try: _pp.write_text(txt, encoding="utf-8")
                except: pass
        except: pass
        try:
            self.log(self.tr("msg_token_saved"))
            try: self._refresh_auth_status()
            except: pass
        except: pass

    def choose_dir(self):
        d=filedialog.askdirectory()
        if d:
            try:
                pathlib.Path(d).mkdir(parents=True, exist_ok=True)
            except: pass
            self.var_save_dir.set(d)

    def on_method_change(self):
        m=self.var_method.get()
        body=DEFAULT_BODIES.get(m,{})
        if m=="QueryAllFiles":
            body=dict(body)
            body["parentId"]=self.var_parent.get().strip() or "0"
            body["spaceType"]=self.var_space.get().strip() or "1"
        self.txt_body.delete("1.0", tk.END)
        self.txt_body.insert("1.0", json.dumps(body, ensure_ascii=False, indent=2))

    def log(self, msg):
        ts=time.strftime("%H:%M:%S")
        def do():
            self.txt_log.insert(tk.END, f"[{ts}] {msg}\n")
            self.txt_log.see(tk.END)
            self.status.set(msg[:140])
            if hasattr(self, "lbl_share_status"):
                self.lbl_share_status.config(text=msg[:56])
        self.after(0, do)
        print(f"[{ts}] {msg}")

    def get_body_dict(self):
        raw=self.txt_body.get("1.0", tk.END).strip()
        if not raw:
            return {}
        return json.loads(raw)

    def do_parse_share(self):
        raw=self.var_share_url.get().strip()
        if self._placeholder_active or not raw or "pan.wo.cn" not in raw:
            self.log(self.tr("msg_paste_valid"))
            try:
                self.lbl_share_status.config(text=self.tr("msg_paste_first"), fg="#cc0000")
            except:
                pass
            return
        url=raw
        info=parse_share_url(url)
        if "_err" in info or not info.get("shareId"):
            self.log(f"{self.tr('msg_parse_fail')}: {info}")
            messagebox.showerror(self.tr("msg_parse_fail"), str(info))
            return
        self.share_ctx=info
        self.share_dir_stack=[{"name":"All Files","id":""}]
        self.share_dir_ids=[""]
        self.mode="share"
        self.var_crumb.set("All Files")
        self.cat_list.selection_clear(0, tk.END)
        self.cat_list.selection_set(0)
        self.log(f"Parsed shareId={info['shareId']} shareCode={info['shareCode']} -> fetching root")
        try:
            self.lbl_share_status.config(text=self.tr("msg_parse_ok"), fg="#0AA06E")
        except:
            pass
        self._placeholder_active=False
        self.ent_share.config(fg="#222222")
        j,d=query_share_detail(info["shareId"], info["shareCode"], info["clientId"])
        if j.get("_code")!="0000":
            self.log(f"ShareFileDetail failed {j.get('_code')} {j.get('_desc')} {j}")
            return
        files=[]
        if isinstance(d, list):
            files=d
        elif isinstance(d, dict) and "files" in d:
            files=d["files"]
        self.log(f"Root {len(files)} folders")
        self._share_loading=False
        self._pending_dir_id=None
        self._pending_dir_name=""
        self.populate_tree(files, share_mode=True)

    def do_share_root(self):
        if not self.share_ctx:
            self.log(self.tr("msg_parse_share_first"))
            return
        self.share_dir_stack=[{"name":"All Files","id":""}]
        self.share_dir_ids=[""]
        self.var_crumb.set("All Files")
        self._share_loading=True
        j,d=query_share_detail(self.share_ctx["shareId"], self.share_ctx["shareCode"], self.share_ctx["clientId"])
        if j.get("_code")!="0000":
            # throttle login popup for detail fails too
            try: self._maybe_show_login(j.get("_code"))
            except: pass
            self.log(f"ShareFileDetail failed {j.get('_code')} {j.get('_desc')}")
            return
        files=d if isinstance(d,list) else d.get("files",[]) if isinstance(d,dict) else []
        self._share_loading=False
        self._pending_dir_id=None
        self._pending_dir_name=""
        self.populate_tree(files, share_mode=True)

    def do_share_up(self):
        if not self.share_ctx or len(self.share_dir_stack)<=1:
            self.log(self.tr("msg_already_root"))
            return
        self.share_dir_stack.pop()
        self.share_dir_ids.pop()
        self.var_crumb.set("/".join(x["name"] for x in self.share_dir_stack))
        target_id=self.share_dir_ids[-1]
        if target_id=="":
            self.do_share_root()
        else:
            self.do_share_list_dir(target_id)

    def do_share_list_dir(self, directory_id):
        if not self.share_ctx:
            self.log(self.tr("msg_parse_share_first"))
            return
        if getattr(self, "_share_loading", False):
            self.log("share loading, ignored click")
            return
        self._share_loading=True
        token=self._get_token()
        try:
            cur_name = getattr(self, "_pending_dir_name", "") or (self.share_dir_stack[-1]["name"] if self.share_dir_stack else directory_id)
            if not cur_name or cur_name==directory_id:
                cur_name = getattr(self, "_pending_dir_name", "") or cur_name
        except:
            cur_name = getattr(self, "_pending_dir_name", "") or directory_id
        self._pending_dir_id = directory_id
        self._pending_dir_name = cur_name
        if not directory_id or directory_id=="0":
            self.log("invalid directoryId 0 - share subdirs use id not fid (bug fixed)")
            self._share_loading=False
            self._pending_dir_id=None
            return
        self.log(f"[debug] QueryShareFiles id={directory_id} name={cur_name} token_len={len(token)} clientId={self.share_ctx.get('clientId')} shareId={self.share_ctx.get('shareId')}")
        def _work():
            last_j, last_d = None, None
            for attempt in range(2):
                try:
                    j,d=query_share_files(self.share_ctx["shareId"], directory_id, self.share_ctx["clientId"], token=token)
                except Exception as e:
                    j={"_code": None, "_desc": str(e), "_err": str(e)}
                    d={}
                raw_code=j.get("_code")
                if j.get("_err") or j.get("_http") or raw_code is None:
                    import time as _t
                    _t.sleep(0.6 if attempt==0 else 0)
                    last_j, last_d = j, d
                    if attempt==0:
                        continue
                last_j, last_d = j, d
                break
            j, d = last_j, last_d
            raw_code=j.get("_code")
            raw_desc=j.get("_desc")
            try:
                dk=list(d.keys()) if isinstance(d, dict) else type(d).__name__
                self.log("QueryShareFiles rsp " + str(raw_code) + " " + str(raw_desc) + " d_keys=" + str(dk)[:160])
            except Exception as _e:
                self.log("rsp log err " + str(_e))
            def _finish():
                try:
                    if raw_code!="0000":
                        is_auth_err = str(raw_code) in ("1000", "130006", "130005", "1001", "401", "403")
                        if is_auth_err:
                            if not token:
                                self.log(f"QueryShareFiles failed {raw_code} {raw_desc} - {self.tr('msg_login_browse')}")
                                try:
                                    self.lbl_share_status.config(text=self.tr("msg_login_browse")[:18], fg="#cc0000")
                                except:
                                    pass
                            elif str(raw_code)=="130006":
                                self.log(f"QueryShareFiles failed {raw_code} {raw_desc} - {self.tr('msg_no_perm')} / token_len={len(token)} -> 请确认已点击 去登录 并显示 ●已登录，仍失败则该子目录未包含在分享范围内")
                                try:
                                    self.lbl_share_status.config(text=self.tr("msg_no_perm")[:18], fg="#cc0000")
                                except:
                                    pass
                            else:
                                self.log(f"QueryShareFiles failed {raw_code} {raw_desc} - {self.tr('msg_token_expired')}")
                                try:
                                    self.lbl_share_status.config(text=self.tr("msg_token_expired")[:18], fg="#cc0000")
                                except:
                                    pass
                            self._maybe_show_login(raw_code)
                        else:
                            if str(raw_code)=="None":
                                self.log(f"QueryShareFiles failed {raw_code} {raw_desc} {j} - 若令牌已过期请重新获取 accesstoken")
                            else:
                                self.log(f"QueryShareFiles failed {raw_code} {raw_desc}")
                    else:
                        _d = d.get("data") if isinstance(d, dict) and d.get("_fallback_decrypted") else d
                        files = _d.get("fileList") or _d.get("files") or _d.get("data") or [] if isinstance(_d, dict) else []
                        if isinstance(files, dict):
                            files = files.get("fileList") or files.get("list") or []
                        if not isinstance(files, list):
                            files = []
                        self.share_dir_stack.append({"id": directory_id, "name": cur_name})
                        self._update_crumb()
                        self.populate_tree(files, share_mode=True)
                        self.log("Dir " + str(directory_id) + " -> " + str(len(files)) + " items")
                        self._pending_dir_id=None
                        try:
                            self.lbl_share_status.config(text=self.tr("msg_parse_ok"), fg="#0AA06E")
                        except:
                            pass
                except Exception as _ex:
                    try:
                        import traceback; self.log(f"_finish error {_ex} " + traceback.format_exc()[:600])
                    except: pass
                finally:
                    self._share_loading=False
            self.after(0, _finish)
        threading.Thread(target=_work, daemon=True).start()

    def on_tree_double(self, event):
        if getattr(self, "_share_loading", False):
            # ignore rapid double clicks while loading
            return
        sel=self.tree.selection()
        if not sel:
            threading.Thread(target=self.do_get_urls, daemon=True).start()
            return
        iid=sel[0]
        try:
            idx=self.tree.index(iid)
        except:
            idx=-1
        if 0 <= idx < len(self.files_cache):
            f=self.files_cache[idx]
            # robust folder detection: fileType==0, type==0, isFolder, directory, or fid=="0" indicates folder container
            raw_type = f.get("fileType")
            if raw_type is None: raw_type = f.get("type")
            try:
                is_folder = str(raw_type) == "0" or str(raw_type) == "2" or bool(f.get("isFolder")) or bool(f.get("directory")) or f.get("isDirectory")
            except:
                is_folder = False
            # also show [D] prefix indicates folder
            try:
                vals = self.tree.item(iid, "values")
                if vals and vals[0].startswith("[D] "):
                    is_folder = True
            except:
                pass
            if self.mode=="share" and is_folder:
                # Share: directoryId is `id` (32-hex). For share subdirs fid is "0" - must use id.
                did=str(f.get("id") or f.get("fileId") or "").strip()
                if not did or did=="0":
                    did=str(f.get("id") or f.get("fid") or "").strip()
                    if did=="0":
                        did=""
                if not did:
                    self.log(self.tr("msg_folder_no_id"))
                    return
                try:
                    cur_disp = str(f.get("fileName") or f.get("name") or did)
                except:
                    cur_disp = did
                # show pending path immediately
                base = self.var_crumb.get().strip()
                self.var_crumb.set((base + "/" + cur_disp).strip("/"))
                # pass display name to do_share_list_dir so cur_name is correct
                threading.Thread(target=lambda did=did, nm=cur_disp: self._enter_share_dir(did, nm), daemon=True).start()
                return
        if self.mode=="share":
            threading.Thread(target=self.do_share_download_selected, daemon=True).start()
        else:
            threading.Thread(target=self.do_get_urls, daemon=True).start()

    def _enter_share_dir(self, did, disp_name):
        self._pending_dir_name = disp_name
        self._pending_dir_id = did
        self.do_share_list_dir(did)

    def do_share_download_selected(self):
        fids=self.get_selected_fids()
        if not fids:
            self.log(self.tr("msg_select_files"))
            return
        if not self.share_ctx:
            self.log(self.tr("msg_parse_share_first"))
            return
        token=self._get_token()
        fid_is_folder={str(f.get("fid") or f.get("fileId") or f.get("id") or ""): str(f.get("fileType") or f.get("type") or "")=="0" for f in getattr(self, "files_cache", [])}
        file_fids=[fid for fid in fids if not fid_is_folder.get(str(fid), False)]
        if not file_fids:
            file_fids=[fid for fid in fids if str(fid).strip() and str(fid)!="0"]
        self.log(f"Share download fidList={file_fids[:5]}... total {len(file_fids)}")
        j,d=get_share_download_url(file_fids, self.share_ctx["clientId"], "-1", token=token)
        if j.get("_code")!="0000":
            _c=j.get("_code")
            _d=j.get("_desc")
            is_auth = str(_c) in ("1000","130006","130005","1001","401","403")
            if is_auth:
                if not token:
                    self.log(f"GetDownloadUrl failed {_c} {_d} - {self.tr('msg_login_download')}")
                    try: self.lbl_share_status.config(text=self.tr("msg_login_download")[:14], fg="#cc0000")
                    except: pass
                else:
                    # token present but still auth fail -> expired / no perm -> prompt re-login
                    key = "msg_no_perm" if str(_c)=="130006" else "msg_token_expired"
                    self.log(f"GetDownloadUrl failed {_c} {_d} - {self.tr(key)}")
                self._maybe_show_login(_c)
            else:
                self.log(f"GetDownloadUrl failed {_c} {_d} - {self.tr('msg_folder_error')}")
            return
        urls=self._normalize_share_urls(d)
        # enrich urls with exact names from listing (downloadUrl often returns only fid+url, no fileName)
        fid_to_meta={}
        try:
            for f in getattr(self, "files_cache", []):
                fid=str(f.get("fid") or f.get("fileId") or f.get("id") or "").strip()
                if fid:
                    fid_to_meta[fid]=f
        except: pass
        for u in urls:
            fid=str(u.get("fid") or u.get("fileId") or u.get("id") or "").strip()
            meta=fid_to_meta.get(fid)
            if meta:
                # inject exact name+suffix so _real_fname recovers true suffix
                if not u.get("fileName") and meta.get("fileName"):
                    u["fileName"]=meta.get("fileName")
                if not u.get("fileName") and meta.get("fileDescName"):
                    u["fileName"]=meta.get("fileDescName")
                if not u.get("fileName") and meta.get("name"):
                    u["fileName"]=meta.get("name")
                # also carry size/ext for display
                for k in ("fileSize","size","fileExt","fileSuffix","ext"):
                    if not u.get(k) and meta.get(k):
                        u[k]=meta.get(k)
        self._last_urls=urls
        # diagnostic if still name-less
        if urls:
            sample=urls[0]
            self.log(f"sample url keys={list(sample.keys())[:12]} fileName={(sample.get('fileName') or sample.get('name') or '')[:80]}")
        self.log(f"Got {len(urls)} links, downloading")
        if not urls:
            self.log(f"no urls parsed — raw keys={list(d.keys()) if isinstance(d, dict) else type(d)} raw={str(d)[:800]}")
            self.log("提示：若 raw 中无 downloadUrl，多为 token 过期 / 选中的是文件夹而非文件 — 请先点 去登录 再勾选文件")
        self.download_urls(urls)

    def do_share_download_all(self):
        if not self.share_ctx:
            self.log(self.tr("msg_parse_share_first"))
            return
        fids=[]
        for f in self.files_cache:
            if str(f.get("fileType") or f.get("type") or "")=="0":
                continue
            fid=str(f.get("fid") or f.get("fileId") or f.get("id") or "")
            if fid:
                fids.append(fid)
        if not fids:
            self.log(self.tr("msg_no_files"))
            return
        token=self._get_token()
        j,d=get_share_download_url(fids, self.share_ctx["clientId"], "-1", token=token)
        if j.get("_code")!="0000":
            _c=j.get("_code")
            _d=j.get("_desc")
            is_auth = str(_c) in ("1000","130006","130005","1001","401","403")
            if is_auth:
                if not token:
                    self.log(f"GetDownloadUrl failed {_c} {_d} - {self.tr('msg_login_batch')}")
                else:
                    key = "msg_no_perm" if str(_c)=="130006" else "msg_token_expired"
                    self.log(f"GetDownloadUrl failed {_c} {_d} - {self.tr(key)}")
                self._maybe_show_login(_c)
            else:
                self.log(f"GetDownloadUrl failed {_c} {_d}")
            return
        urls=self._normalize_share_urls(d)
        # enrich as above for batch-all
        fid_to_meta2={}
        try:
            for f in getattr(self, "files_cache", []):
                fid=str(f.get("fid") or f.get("fileId") or f.get("id") or "").strip()
                if fid: fid_to_meta2[fid]=f
        except: pass
        for u in urls:
            fid=str(u.get("fid") or u.get("fileId") or u.get("id") or "").strip()
            meta=fid_to_meta2.get(fid)
            if meta:
                if not u.get("fileName") and meta.get("fileName"):
                    u["fileName"]=meta.get("fileName")
                for k in ("fileSize","size","fileExt","fileSuffix","ext"):
                    if not u.get(k) and meta.get(k):
                        u[k]=meta.get(k)
        self._last_urls=urls
        if urls:
            self.log(f"sample url keys={list(urls[0].keys())[:12]} fileName={(urls[0].get('fileName') or urls[0].get('name') or '')[:80]}")
        self.log(f"Got {len(urls)} links, downloading")
        if not urls:
            self.log(f"no urls parsed — raw keys={list(d.keys()) if isinstance(d, dict) else type(d)} raw={str(d)[:800]}")
            self.log("提示：若 raw 中无 downloadUrl，多为 token 过期 / 选中的是文件夹而非文件 — 请先点 去登录 再勾选文件")
        self.download_urls(urls)

    def do_send(self):
        token=self._get_token()
        cid=self.var_cid.get().strip() or "1001000001"
        method=self.var_method.get().strip()
        try:
            body=self.get_body_dict()
        except Exception as e:
            self.log(str(e))
            return
        self.log(f"POST {method} body={json.dumps(body, ensure_ascii=False)[:700]}")
        try:
            j, data=post_wohome(method, body, token, cid)
            self.log(f"RSP_CODE={j.get('RSP',{}).get('RSP_CODE')} DESC={j.get('RSP',{}).get('RSP_DESC')}")
            pretty=json.dumps(data if data is not None else j, ensure_ascii=False, indent=2)
            self.log(pretty[:9000])
            self.try_populate_from_data(data)
            self.mode="wohome"
        except Exception as e:
            self.log(f"request failed: {e}")

    def try_populate_from_data(self, data):
        files=None
        if isinstance(data, dict):
            for k in ["fileList","list","data","files","result","records"]:
                v=data.get(k)
                if isinstance(v, list) and v and isinstance(v[0], dict):
                    files=v
                    break
            if files is None:
                for v in data.values():
                    if isinstance(v, list) and v and isinstance(v[0], dict) and ("fileName" in v[0] or "name" in v[0] or "fid" in v[0]):
                        files=v
                        break
        elif isinstance(data, list) and data and isinstance(data[0], dict):
            files=data
        if files:
            self.populate_tree(files)

    def populate_tree(self, files, share_mode=False):
        # chunked insert to keep UI responsive for large dirs
        def do():
            try:
                self._checked_iids.clear(); self._checked_fids.clear()
            except: pass
            try: self._refresh_check_header()
            except: pass
            self.tree.delete(*self.tree.get_children())
            self.files_cache=files
            if share_mode:
                self.mode="share"
            # prepare rows off-thread already done; insert in chunks via after_idle
            total=len(files)
            chunk=200
            # disable redraw briefly not available in ttk, so use after chunking
            def insert_chunk(start):
                end=min(start+chunk, total)
                for idx in range(start, end):
                    f=files[idx]
                    name=f.get("fileName") or f.get("name") or f.get("displayName") or str(f.get("id") or f.get("fid") or "")
                    fid=f.get("fid") or f.get("fileId") or f.get("id") or ""
                    size=f.get("fileSize") or f.get("size") or f.get("length") or ""
                    if isinstance(size, int):
                        if size>1024*1024:
                            size_s=f"{size/1024/1024:.1f} MB"
                        elif size>1024:
                            size_s=f"{size/1024:.1f} KB"
                        else:
                            size_s=f"{size} B"
                    else:
                        size_s=str(size) if size else ""
                    ftype=f.get("fileType") or f.get("type") or ("dir" if f.get("isFolder") or f.get("directory") else "")
                    if share_mode and ftype=="0":
                        ftype=self.tr("type_folder")
                    elif ftype=="1":
                        ftype=self.tr("type_file")
                    tag="odd" if idx%2 else "even"
                    prefix = "[D] " if ftype==self.tr("type_folder") else ""
                    prog=""
                    # progress col: show queued/done later
                    disp_size=size_s
                    chk = "\u2611" if fid in getattr(self, "_checked_fids", set()) else "\u2610"
                    # for folders without fid keep unchecked
                    if ftype==self.tr("type_folder") and not fid:
                        chk="\u2610"
                    self.tree.insert("", tk.END, values=(prefix+name, fid, disp_size, ftype, prog, chk), tags=(tag,))
                if end < total:
                    self.after(1, lambda: insert_chunk(end))
                else:
                    self.log(f"Loaded {total} (mode={self.mode})")
                    self.lbl_count.config(text=f"{total}")
                    try: self.lbl_left_info.config(text=f"{total} - {self.var_crumb.get()}")
                    except: pass
            insert_chunk(0)
        self.after(0, do)

    def do_list(self):
        self.var_method.set("QueryAllFiles")
        body={"parentId": self.var_parent.get().strip() or "0","pageNum":1,"pageSize":200,"orderBy":"1","spaceType": self.var_space.get().strip() or "1"}
        self.after(0, lambda: (self.txt_body.delete("1.0", tk.END), self.txt_body.insert("1.0", json.dumps(body, ensure_ascii=False, indent=2))))
        self.after(60, lambda: threading.Thread(target=self.do_send, daemon=True).start())

    def get_selected_fids(self):
        # checked on right has highest priority (multi-select via checkboxes)
        fids=[]
        if getattr(self, "_checked_fids", None):
            for iid in list(getattr(self, "_checked_iids", set())):
                try:
                    vals=self.tree.item(iid, "values")
                    if len(vals)>=2:
                        fid=str(vals[1]).strip()
                        if fid and fid!="0":
                            fids.append(fid)
                except: pass
            # also collect via _checked_fids fallback (for stale iids after repopulate)
            if not fids:
                for fid in list(self._checked_fids):
                    if fid and str(fid)!="0":
                        fids.append(str(fid))
            if fids:
                return fids
        sel=self.tree.selection()
        if sel:
            for iid in sel:
                try:
                    vals=self.tree.item(iid, "values")
                    fid=vals[1] if len(vals)>=2 else ""
                    if fid:
                        fids.append(str(fid))
                except: pass
        if not fids and self.files_cache:
            for f in self.files_cache:
                fid=str(f.get("fid") or f.get("fileId") or f.get("id") or "")
                is_dir=str(f.get("fileType") or f.get("type") or "")=="0"
                if fid and not is_dir:
                    fids.append(fid)
                    break
        return fids

    def do_get_urls(self):
        token=self._get_token()
        cid=self.var_cid.get().strip() or "1001000001"
        space=self.var_space.get().strip() or "1"
        fids=self.get_selected_fids()
        if not fids:
            self.log(self.tr("no_selection"))
            return
        self.log(f"GetDownloadUrl fidList={fids[:5]}... total {len(fids)}")
        try:
            j, data=post_wohome("GetDownloadUrl", {"fidList": fids, "spaceType": space}, token, cid)
            self.log(json.dumps(data, ensure_ascii=False, indent=2)[:9000])
            urls=[]
            if isinstance(data, list):
                urls=data
            elif isinstance(data, dict):
                for k in ["list","fileList","data","urls"]:
                    if isinstance(data.get(k), list):
                        urls=data.get(k)
                        break
                if not urls:
                    urls=[v for v in data.values() if isinstance(v, dict) and "downloadUrl" in v]
                    if not urls and "downloadUrl" in data:
                        urls=[data]
            self._last_urls=urls
            self.log(f"got {len(urls)} urls")
        except Exception as e:
            self.log(f"GetDownloadUrl failed: {e}")

    def do_download_selected(self):
        if not self._last_urls:
            self.log(self.tr("click_get_urls"))
            return
        self.download_urls(self._last_urls)

    def do_download_all(self):
        fids=self.get_selected_fids()
        if not fids:
            self.log(self.tr("no_files_dl"))
            return
        token=self._get_token()
        if not token:
            self.log(self.tr("fill_token"))
            return
        cid=self.var_cid.get().strip() or "1001000001"
        space=self.var_space.get().strip() or "1"
        try:
            j, data=post_wohome("GetDownloadUrl", {"fidList": fids, "spaceType": space}, token, cid)
            urls=data if isinstance(data, list) else data.get("list") or data.get("fileList") or []
            if not urls and isinstance(data, dict):
                urls=[v for v in data.values() if isinstance(v, dict) and "downloadUrl" in v]
            self._last_urls=urls
            self.download_urls(urls)
        except Exception as e:
            self.log(f"get urls failed: {e}")


    def _update_file_progress(self, fid, pct, speed=""):
        try:
            for iid in self.tree.get_children():
                vals=self.tree.item(iid, "values")
                if len(vals)>=5 and str(vals[1])==str(fid):
                    # keep chk column if present (6 cols)
                    chk = vals[5] if len(vals)>=6 else ""
                    name, fidv, size, typ, _ = vals[0], vals[1], vals[2], vals[3], vals[4]
                    txt = f"{pct}%" if pct<100 else self.tr("dl_done")
                    if speed and pct<100:
                        txt += f" {speed}"
                    if len(vals)>=6:
                        self.tree.item(iid, values=(name, fidv, size, typ, txt, chk))
                    else:
                        self.tree.item(iid, values=(name, fidv, size, typ, txt))
                    try:
                        self.tree.item(iid, tags=("downloading",))
                        if pct>=100:
                            self.tree.item(iid, tags=("done",))
                    except:
                        pass
                    break
        except:
            pass

    def _start_download_thread(self, urls):
        save_dir=(self.var_save_dir.get().strip() or "D:\沃盘下载器\下载").strip()
        import os as _os
        _os.makedirs(save_dir, exist_ok=True)
        total=len(urls)
        try: workers=max(1, min(10, int(self.var_dl_threads.get().strip() or "3")))
        except: workers=3
        self.log(f"start download {total} files, workers={workers}, dir={save_dir}")
        self.after(0, lambda: self.progress.config(maximum=total if total else 1, value=0))
        self._dl_active=True
        def pulse():
            if getattr(self, "_dl_active", False):
                try:
                    self.progress.config(mode="determinate")
                except:
                    pass
                self.after(200, pulse)
        self.after(200, pulse)
        # populate download queue — do it inline on main thread so list is never empty
        # (we are inside _start_download_thread which runs off UI thread, so we must schedule but keep each closure bound)
        queue_snapshot=[]
        for idx0, _q in enumerate(urls, 1):
            _qn=self._real_fname(_q, idx0)
            _qf=str(_q.get("fid") or _q.get("fileId") or _q.get("id") or _q.get("file_id") or _q.get("fidList") or _qn).strip()
            _qs=_q.get("fileSize") or _q.get("size") or _q.get("file_size") or _q.get("fileLength") or ""
            if isinstance(_qs,int): _qs=f"{_qs/1024/1024:.1f} MB" if _qs>1024*1024 else f"{_qs/1024:.1f} KB" if _qs>1024 else f"{_qs} B"
            else: _qs=str(_qs) if _qs else ""
            queue_snapshot.append((_qn,_qf,_qs))
        # schedule each add with its own bound args — and also log immediately so empty is visible
        self.log(f"queue -> {len(queue_snapshot)} rows pending insert")
        for _qn,_qf,_qs in queue_snapshot:
            self.after(0, lambda n=_qn, f=_qf, s=_qs: self._dl_add(n, f, s))
        # in case after() is delayed, also pump one synchronous add if we are on main thread (rare)
        try:
            import threading as _th0
            if _th0.current_thread() is _th0.main_thread():
                for _qn,_qf,_qs in queue_snapshot:
                    self._dl_add(_qn,_qf,_qs)
        except: pass
        import time as _time
        import threading as _th
        _done=[0]
        _lock=_th.Lock()
        def _download_one(idx, item):
            # respect pause before starting each file
            try: self._dl_pause_evt.wait()
            except: pass
            url=item.get("downloadUrl") or item.get("url") or item.get("downloadURL") or ""
            fname=self._real_fname(item, idx)
            fid=str(item.get("fid") or item.get("fileId") or item.get("id") or item.get("file_id") or "").strip()
            if not url:
                self.log(f"skip {fname}: no url")
                with _lock:
                    _done[0]+=1
                    self.after(0, lambda v=_done[0]: self.progress.config(value=v))
                return
            # keep exact suffix: dest uses sanitized real name directly
            dest=pathlib.Path(save_dir)/fname
            part=pathlib.Path(str(dest) + ".part")
            # resume: if .part exists larger than 0, try Range
            resume_from=0
            if part.exists():
                try: resume_from=part.stat().st_size
                except: resume_from=0
            # if final exists and no .part, avoid overwrite
            if dest.exists() and not part.exists():
                # do not overwrite — keep suffix, just add (1)
                base=dest.stem; suf=dest.suffix
                dest=pathlib.Path(save_dir)/f"{base} ({int(_time.time())%10000}){suf}"
                part=pathlib.Path(str(dest) + ".part")
                resume_from=0
            self.log(f"[{idx}/{total}] download {fname} -> {dest}")
            if fid:
                self.after(0, lambda fid=fid: self._update_file_progress(fid, 0))
                self.after(0, lambda fid=fid, fn=fname: self._dl_update(fid or fn, 0))
            try:
                headers={"User-Agent":"Mozilla/5.0"}
                mode="wb"; downloaded=resume_from
                if resume_from>0:
                    headers["Range"]=f"bytes={resume_from}-"
                    mode="ab"
                req=urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=600) as resp:
                    # 206 means resume, 200 means restart
                    code=getattr(resp, "status", 200)
                    if code==200 and resume_from>0:
                        # server ignored Range — restart
                        try: part.unlink()
                        except: pass
                        downloaded=0; mode="wb"
                    total_bytes=None
                    try:
                        cl=resp.headers.get("Content-Length") or resp.headers.get("content-length")
                        if cl: total_bytes=int(cl) + (resume_from if code==206 else 0)
                    except: pass
                    t0=_time.time(); last_t=t0; last_bytes=downloaded
                    # update status to Downloading
                    self.after(0, lambda fid=fid, fn=fname: self._dl_update(fid or fn, int(downloaded*100/total_bytes) if total_bytes else 0, status="Downloading"))
                    with open(part, mode) as out:
                        while True:
                            # per-file + global pause
                            try: self._dl_pause_evt.wait()
                            except: pass
                            try:
                                __evt=getattr(self, "_dl_events", {}).get(str(fid)) or getattr(self, "_dl_events", {}).get(fname) or getattr(self, "_dl_events", {}).get(str(self._dl_map.get(str(fid)) or self._dl_map.get(fname) or ""))
                                if __evt: __evt.wait()
                            except: pass
                            chunk=resp.read(1024*512)
                            if not chunk: break
                            out.write(chunk); downloaded+=len(chunk)
                            now=_time.time()
                            if now - last_t >= 0.28:
                                pct=int(downloaded*100/total_bytes) if total_bytes else min(99, int(downloaded/1024/1024*2))
                                spd_bytes=(downloaded-last_bytes)/max(0.28, now-last_t)
                                if spd_bytes>1024*1024: spd=f"{spd_bytes/1024/1024:.1f} MB/s"
                                elif spd_bytes>1024: spd=f"{spd_bytes/1024:.0f} KB/s"
                                else: spd=f"{int(spd_bytes)} B/s"
                                self.after(0, lambda p=pct, s=spd, fid=fid, fn=fname: (self._update_file_progress(fid, p, s), self._dl_update(fid or fn, p, s)))
                                last_t=now; last_bytes=downloaded
                    # rename .part -> dest on success
                    try:
                        if part.exists():
                            part.replace(dest)
                    except: pass
                    if fid:
                        self.after(0, lambda fid=fid, fn=fname: (self._update_file_progress(fid, 100), self._dl_update(fid or fn, 100)))
                self.log(f"done {fname}")
            except Exception as e:
                self.log(f"download failed {fname}: {e}")
                if fid:
                    self.after(0, lambda fid=fid, fn=fname: (self._update_file_progress(fid, 0, "failed"), self._dl_update(fid or fn, 0, "failed", status="Failed")))
            finally:
                with _lock:
                    _done[0]+=1
                    self.after(0, lambda v=_done[0]: self.progress.config(value=v))
        # run pool
        self._dl_active=True
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            self._dl_executor=ex
            futs=[ex.submit(_download_one, idx, it) for idx, it in enumerate(urls, 1)]
            try:
                for f in concurrent.futures.as_completed(futs): f.result()
            except Exception as e:
                self.log(f"pool error {e}")
        self._dl_active=False
        self.after(0, lambda: self.progress.config(value=total))
        self.log(f"all done dir: {save_dir}")
        try: _os.startfile(save_dir)
        except: pass

    def download_urls(self, urls):
        if not urls:
            self.log(self.tr("no_files_dl"))
            # also surface raw keys hint already logged in caller
            return
        # log before thread so queue visibly filling
        try: self.log(f"enqueue {len(urls)} files -> queue")
        except: pass
        threading.Thread(target=lambda: self._start_download_thread(urls), daemon=True).start()



    def _sanitize_fname(self, name: str) -> str:
        # keep extension, replace only illegal chars
        name = (name or "").strip()
        if not name:
            return "file"
        # Windows illegal: \ / : * ? " < > |
        bad = set('\\/:*?"<>|')
        out = "".join("_" if c in bad else c for c in name)
        # trim trailing dots/spaces (Windows)
        out = out.rstrip(" .")
        return out or "file"

    def _real_fname(self, item, idx: int) -> str:
        raw = (item.get("fileName") or item.get("file_name") or item.get("filename") or item.get("name") or item.get("fileDescName") or item.get("displayName") or item.get("file") or f"file_{idx}")
        # keep exact suffix — if raw has no dot but server gave ext separately, append it (preserve case)
        ext = (item.get("fileExt") or item.get("fileSuffix") or item.get("ext") or item.get("suffix") or "")
        if ext:
            # normalize '.' handling but do not strip raw’s own ext
            norm_ext = ext if str(ext).startswith(".") else "." + str(ext)
            if "." not in str(raw).rsplit("/",1)[-1]:
                raw = str(raw) + norm_ext
            # else keep raw as-is to preserve exact suffix case like .MKV
        return self._sanitize_fname(str(raw))

    def _normalize_share_urls(self, d):
        """Share GetDownloadUrl returns varied shapes: list / {list} / {fileList} / {data:{fileList}} / single {downloadUrl} / fallback wrapper."""
        if d is None:
            return []
        # unwrap fallback wrapper { _fallback_... , data: ... }
        if isinstance(d, dict) and "_fallback_decrypted" in d and "data" in d:
            d = d["data"]
        if isinstance(d, list):
            return d
        if isinstance(d, dict):
            # single file direct
            if "downloadUrl" in d or "downloadURL" in d or "url" in d:
                return [d]
            for k in ("list","fileList","data","urls","downloadList","result","downloadUrls","links","items"):
                v = d.get(k)
                if isinstance(v, list) and v:
                    return v
                if isinstance(v, dict):
                    # nested like data:{fileList:[...]}
                    for k2 in ("fileList","list","urls"):
                        v2 = v.get(k2)
                        if isinstance(v2, list) and v2:
                            return v2
                    if "downloadUrl" in v:
                        return [v]
            # scan any dict value containing downloadUrl
            cand = [v for v in d.values() if isinstance(v, dict) and ("downloadUrl" in v or "downloadURL" in v or "url" in v)]
            if cand:
                return cand
            # scan any list value containing url dicts
            for v in d.values():
                if isinstance(v, list) and v and isinstance(v[0], dict) and any("downloadUrl" in x or "url" in x for x in v):
                    return v
        return []

    def _toggle_check(self, iid):
        try:
            vals=self.tree.item(iid, "values")
            if not vals or len(vals)<6: return
            fid=str(vals[1]).strip() if len(vals)>=2 else ""
            chk=vals[5] if len(vals)>=6 else "\u2610"
            is_checked = iid in getattr(self, "_checked_iids", set())
            if is_checked:
                self._checked_iids.discard(iid)
                if fid: self._checked_fids.discard(fid)
                chk="\u2610"
            else:
                # do not check folders without fid
                try:
                    idx=self.tree.index(iid)
                    f=self.files_cache[idx] if 0 <= idx < len(self.files_cache) else {}
                    is_folder = str(f.get("fileType") or f.get("type") or "")=="0"
                    if is_folder and (not fid or fid=="0"):
                        # still allow check but warn? allow toggle for folder entry via double click, not download
                        pass
                except: pass
                self._checked_iids.add(iid)
                if fid and fid!="0": self._checked_fids.add(fid)
                chk="\u2611"
            self.tree.item(iid, values=(vals[0], vals[1], vals[2], vals[3], vals[4], chk))
            self._refresh_check_header()
            self._update_selection_status()
        except: pass
    def _refresh_check_header(self):
        try:
            total=len(self.tree.get_children())
            checked=len(getattr(self, "_checked_iids", set()))
            head="\u2611" if total>0 and checked==total else "\u2610" if checked==0 else "\u2612"
            self.tree.heading("chk", text=head)
        except: pass
    def _clear_all_checks(self):
        try:
            for iid in list(getattr(self, "_checked_iids", set())):
                try:
                    vals=self.tree.item(iid, "values")
                    if len(vals)>=6:
                        self.tree.item(iid, values=(vals[0], vals[1], vals[2], vals[3], vals[4], "\u2610"))
                except: pass
            self._checked_iids.clear()
            self._checked_fids.clear()
            self._refresh_check_header()
            self._update_selection_status()
        except: pass
        return "break"
    def _select_checked(self):
        try:
            self.tree.selection_set(list(getattr(self, "_checked_iids", set())))
            self._update_selection_status()
        except: pass
    def _on_tree_click(self, event):
        try:
            region=self.tree.identify("region", event.x, event.y)
            if region=="heading":
                col=self.tree.identify_column(event.x)
                if col=="#6":
                    total=len(self.tree.get_children())
                    checked=len(getattr(self, "_checked_iids", set()))
                    if checked==total and total>0:
                        self._clear_all_checks()
                    else:
                        # check all files (skip empty fid folders if you want but allow all)
                        for iid in self.tree.get_children():
                            vals=self.tree.item(iid, "values")
                            fid=str(vals[1]).strip() if len(vals)>=2 else ""
                            self._checked_iids.add(iid)
                            if fid and fid!="0": self._checked_fids.add(fid)
                            try: self.tree.item(iid, values=(vals[0], vals[1], vals[2], vals[3], vals[4], "\u2611"))
                            except: pass
                        self._refresh_check_header()
                        self._update_selection_status()
                    return "break"
            elif region=="cell":
                col=self.tree.identify_column(event.x)
                if col=="#6":
                    iid=self.tree.identify_row(event.y)
                    if iid:
                        self._toggle_check(iid)
                        return "break"
        except: pass
    def _on_tree_right_click(self, event):
        try:
            iid=self.tree.identify_row(event.y)
            if iid:
                if iid not in self.tree.selection():
                    self.tree.selection_set(iid)
                self.tree.focus(iid)
            # enable/disable enter folder item based on type
            try:
                sel=self.tree.selection()
                is_folder=False
                if sel:
                    idx=self.tree.index(sel[0])
                    f=self.files_cache[idx] if 0 <= idx < len(self.files_cache) else {}
                    is_folder=str(f.get("fileType") or f.get("type") or "")=="0"
                self.tree_menu.entryconfig(0, state="normal" if is_folder else "disabled")
            except: pass
            self.tree_menu.tk_popup(event.x_root, event.y_root)
        except: pass
        return "break"
    def _ctx_enter_folder(self):
        try: self.on_tree_double(None)
        except: pass
    def _ctx_copy_name(self):
        try:
            sel=self.tree.selection()
            if not sel: return
            vals=self.tree.item(sel[0], "values")
            name=vals[0] if vals else ""
            self.clipboard_clear(); self.clipboard_append(name)
            self.log("copied: "+name[:80])
        except: pass
    def _ctx_copy_id(self):
        try:
            sel=self.tree.selection()
            if not sel: return
            vals=self.tree.item(sel[0], "values")
            fid=vals[1] if len(vals)>=2 else ""
            self.clipboard_clear(); self.clipboard_append(fid)
            self.log("copied id: "+fid)
        except: pass

    def _select_all_files(self):
        try:
            for iid in self.tree.get_children():
                self.tree.selection_add(iid)
                # also tick checkboxes for multi-download
                try:
                    vals=self.tree.item(iid, "values")
                    fid=str(vals[1]).strip() if len(vals)>=2 else ""
                    self._checked_iids.add(iid)
                    if fid and fid!="0": self._checked_fids.add(fid)
                    if len(vals)>=6:
                        self.tree.item(iid, values=(vals[0], vals[1], vals[2], vals[3], vals[4], "\u2611"))
                except: pass
            self._refresh_check_header()
            self._update_selection_status()
        except: pass
        return "break"
    def _dl_clear_done(self):
        try:
            for iid in list(self.dl_tree.get_children()):
                vals=self.dl_tree.item(iid,"values")
                if vals and vals[3] in ("Done","\u5b8c\u6210","done",self.tr("dl_done")):
                    self.dl_tree.delete(iid)
            self.download_queue=[x for x in getattr(self,'download_queue',[]) if x.get('status') not in ('done','Done')]
            self._dl_update_count()
        except: pass
    def _toggle_pause(self):
        # global pause: affects all files
        self._dl_paused = not getattr(self, "_dl_paused", False)
        if self._dl_paused:
            try: self._dl_pause_evt.clear()
            except: pass
            try: self.btn_pause.config(text="继续", bg="#E8F5E9", fg="#2E7D32")
            except: pass
            self.log("已全部暂停")
            # reflect in rows that are still downloading/queued
            try:
                for iid in self.dl_tree.get_children():
                    vals=self.dl_tree.item(iid,"values")
                    if vals and vals[3] in ("Downloading","Queued","排队中"):
                        self.dl_tree.item(iid, values=(vals[0], vals[1], vals[2], "已暂停", "\u25B6 继续"))
            except: pass
        else:
            try: self._dl_pause_evt.set()
            except: pass
            try: self.btn_pause.config(text="暂停", bg="#FFF3E0", fg="#E65100")
            except: pass
            self.log("已全部继续")
            try:
                for iid in self.dl_tree.get_children():
                    vals=self.dl_tree.item(iid,"values")
                    if vals and vals[3]=="已暂停":
                        self.dl_tree.item(iid, values=(vals[0], vals[1], vals[2], "Queued", "\u23F8 暂停"))
            except: pass
            # also resume any per-file paused that were not individually paused before global — just keep their event set
            try:
                for k, evt in list(getattr(self, "_dl_events", {}).items()):
                    # only global controls queued/running; per-file paused stays paused if user paused it before
                    pass
            except: pass
    def _on_dl_click(self, event):
        try:
            col = self.dl_tree.identify_column(event.x)
            row = self.dl_tree.identify_row(event.y)
            if not row: return
            if col == "#5":
                self._toggle_file_pause(row)
        except: pass
    def _on_dl_double(self, event):
        try:
            row = self.dl_tree.identify_row(event.y)
            if not row: return
            vals=self.dl_tree.item(row,"values")
            if vals and vals[3] not in ("\u2714 完成", self.tr("dl_done"), "Done"):
                self._toggle_file_pause(row)
        except: pass
    def _on_dl_right(self, event):
        try:
            row=self.dl_tree.identify_row(event.x) if False else self.dl_tree.identify_row(event.y)
            if row: self.dl_tree.selection_set(row)
            self.dl_menu.tk_popup(event.x_root, event.y_root)
        except: pass
    def _dl_ctx_toggle(self):
        try:
            sel=self.dl_tree.selection()
            if sel: self._toggle_file_pause(sel[0])
        except: pass
    def _dl_ctx_copy_name(self):
        try:
            sel=self.dl_tree.selection()
            if sel:
                vals=self.dl_tree.item(sel[0],"values")
                self.clipboard_clear(); self.clipboard_append(vals[0] if vals else "")
                self.log(f"已复制 {vals[0] if vals else ''}")
        except: pass
    def _toggle_file_pause(self, iid):
        try:
            vals=self.dl_tree.item(iid,"values")
            if not vals: return
            fname=vals[0]; cur_status=vals[3] if len(vals)>=4 else ""
            # find fid via queue
            fid=None
            for q in getattr(self, "download_queue", []):
                if q.get("iid")==iid: fid=q.get("fid"); break
            key=str(fid) if fid else fname
            evt=getattr(self, "_dl_events", {}).get(key) or getattr(self, "_dl_events", {}).get(str(iid))
            if not evt:
                import threading as _th; evt=_th.Event(); evt.set(); self._dl_events[key]=evt; self._dl_events[str(iid)]=evt
            if evt.is_set():
                evt.clear()
                self.dl_tree.item(iid, values=(vals[0], vals[1], vals[2], "已暂停", "\u25B6 继续"))
                self.log(f"已暂停 {fname}")
            else:
                evt.set()
                # if globally paused, keep global paused and warn
                if not getattr(self, "_dl_pause_evt", None) or not self._dl_pause_evt.is_set():
                    self.log(f"{fname} 已就绪，等待全局继续后恢复")
                    self.dl_tree.item(iid, values=(vals[0], vals[1], vals[2], "已暂停", "\u25B6 继续"))
                else:
                    self.dl_tree.item(iid, values=(vals[0], vals[1], vals[2], "Downloading", "\u23F8 暂停"))
                    self.log(f"已继续 {fname}")
        except Exception as e:
            try: self.log(f"toggle fail {e}")
            except: pass
    def _save_dl_threads(self):
        try:
            v=max(1, min(10, int(self.var_dl_threads.get().strip() or "3")))
            self.var_dl_threads.set(str(v))
            pathlib.Path(__file__).parent.joinpath("dl_threads.txt").write_text(str(v), encoding="utf-8")
            try: pathlib.Path(r"E:\联通云盘\dl_threads.txt").write_text(str(v), encoding="utf-8")
            except: pass
        except: pass
    def _dl_update_count(self):
        try:
            n=len(self.dl_tree.get_children())
            self.lbl_dl_count.config(text=str(n))
            try: self.lbl_left_info.config(text=str(len(self.files_cache))+" | DL "+str(n))
            except: pass
        except: pass
    def _dl_add(self, fname, fid, size_s=""):
        try:
            import threading as _th2
            if _th2.current_thread() is not _th2.main_thread():
                self.after(0, lambda n=fname, f=fid, s=size_s: self._dl_add(n, f, s))
                return None
            key=str(fid) if fid else fname
            if key in getattr(self, "_dl_map", {}):
                iid=getattr(self, "_dl_map")[key]
                try:
                    if iid in self.dl_tree.get_children():
                        return iid
                except: pass
            # keep exact suffix — sanitize only illegal chars
            fname = self._sanitize_fname(fname) if hasattr(self, "_sanitize_fname") else fname
            iid=self.dl_tree.insert("", tk.END,values=(fname,"0%",size_s,"排队中","\u23F8 暂停"))
            self.download_queue.append({"fname":fname,"fid":fid,"iid":iid,"status":"queued"})
            try: self._dl_map[key]=iid
            except: self._dl_map={key:iid}
            try: self._dl_map[fname]=iid
            except: pass
            try: self._dl_map[str(iid)]=iid
            except: pass
            # per-file pause event (set = running)
            try:
                import threading as _th3
                evt=_th3.Event(); evt.set()
                self._dl_events[str(fid) if fid else fname]=evt
                self._dl_events[str(iid)]=evt
                self._dl_status[str(iid)]="queued"
            except: pass
            self._dl_update_count()
            try: self.nb_bottom.select(1)
            except: pass
            self.log(f"queue add {fname} fid={fid} size={size_s}")
            return iid
        except Exception as e:
            try: self.log(f"dl add fail {e}")
            except: pass
            return None
    def _dl_update(self, fid_or_fname, pct, speed="", status=None):
        try:
            target=str(fid_or_fname)
            iid=None
            try: iid=getattr(self, "_dl_map", {}).get(target)
            except: iid=None
            if iid and iid in self.dl_tree.get_children():
                vals=self.dl_tree.item(iid,"values")
                if vals:
                    txt=str(pct)+"%" if pct<100 else self.tr("dl_done")
                    if speed and pct<100: txt+= " "+speed
                    new_status=status or (self.tr("dl_done") if pct>=100 else ("Downloading" if pct>0 else "Queued"))
                    # keep action label
                    act = vals[4] if len(vals)>=5 else "\u23F8 暂停"
                    if pct>=100: act="\u2714 完成"
                    elif status=="Paused": act="\u25B6 继续"; new_status="已暂停"
                    elif status=="Failed": act="\u21BB 重试"
                    self.dl_tree.item(iid,values=(vals[0],txt,vals[2],new_status,act))
                    try: self._dl_status[str(iid)]=new_status
                    except: pass
                    for q in self.download_queue:
                        if q.get('iid')==iid:
                            q['status']='done' if pct>=100 else ('failed' if status=='Failed' else ('paused' if status=='Paused' else 'downloading'))
                            break
                    return
            for iid2 in self.dl_tree.get_children():
                vals=self.dl_tree.item(iid2,"values")
                if not vals: continue
                name=vals[0]
                matched=False
                for q in self.download_queue:
                    if q.get('iid')==iid2 and (str(q.get('fid'))==target or q.get('fname')==target or name==target):
                        matched=True; break
                if not matched and (name==target or target in name):
                    matched=True
                if matched:
                    txt=str(pct)+"%" if pct<100 else self.tr("dl_done")
                    if speed and pct<100: txt+= " "+speed
                    new_status=status or (self.tr("dl_done") if pct>=100 else "Downloading" if pct>0 else "Queued")
                    act2 = vals[4] if len(vals)>=5 else "\u23F8 暂停"
                    if pct>=100: act2="\u2714 完成"
                    elif status=="Paused": act2="\u25B6 继续"; new_status="已暂停"
                    elif status=="Failed": act2="\u21BB 重试"
                    self.dl_tree.item(iid2,values=(name,txt,vals[2],new_status,act2))
                    break
        except: pass


    # ---- System tray (pystray) : minimize-to-tray + show/exit ----
    def _tray_make_image(self):
        # prefer OIP.ico / OIP.png bundled next to exe/app
        try:
            import pathlib as _pl
            from PIL import Image as _Image
            try:
                import sys as _sys2
                _exe_dir = _pl.Path(_sys2.executable).parent
            except: _exe_dir = _pl.Path(".")
            import sys as _sys3
            _meipass = getattr(_sys3, "_MEIPASS", None)
            _extra = [_pl.Path(_meipass)] if _meipass else []
            for cand in _extra + [_pl.Path(__file__).parent / "OIP.ico", _pl.Path(__file__).parent / "OIP.png", _exe_dir / "OIP.ico", _exe_dir / "OIP.png", _pl.Path("OIP.ico"), _pl.Path("OIP.png")]:
                try:
                    if cand.exists():
                        if cand.suffix.lower() == ".ico":
                            im = _Image.open(str(cand))
                            # pick largest frame for tray
                            try:
                                im = im.convert("RGBA")
                                # resize to 64 for crisp tray on HiDPI
                                im2 = im.resize((64, 64), _Image.LANCZOS) if im.size != (64,64) else im
                                return im2
                            except Exception:
                                return _Image.open(str(cand))
                        else:
                            return _Image.open(str(cand))
                except Exception:
                    continue
            # fallback: generate a simple WO badge
            from PIL import Image as _Image, ImageDraw as _Draw
            im = _Image.new("RGBA", (64,64), (10,160,110,255))
            dr = _Draw.Draw(im)
            # white play-like arrow in center (same as header badge)
            dr.polygon([(22,18),(22,46),(46,32)], fill=(255,255,255,255))
            return im
        except Exception:
            try:
                from PIL import Image as _Image
                return _Image.new("RGBA", (64,64), (10,160,110,255))
            except Exception:
                return None

    def _tray_start(self):
        if getattr(self, "_tray_icon", None) is not None:
            return
        try:
            import pystray as _ps
            from pystray import MenuItem as _MI, Menu as _M
            from PIL import Image as _Image
        except Exception as e:
            try:
                self.log(f"tray unavailable: {e}")
            except: pass
            return
        image = self._tray_make_image()
        if image is None:
            return
        def _on_show(icon, item):
            try:
                self.after(0, self._tray_show)
            except: pass
        def _on_exit(icon, item):
            try:
                self.after(0, self._app_close)
            except: pass
        menu = _M(_MI("显示主界面", _on_show, default=True), _MI("退出", _on_exit))
        try:
            icon = _ps.Icon("WO Downloader", image, "沃盘下载器 - WO Downloader", menu)
            self._tray_icon = icon
            import threading as _th
            th = _th.Thread(target=icon.run, daemon=True)
            th.start()
            self._tray_thread = th
        except Exception as e:
            try: self.log(f"tray start fail: {e}")
            except: pass
            self._tray_icon = None

    def _tray_stop(self):
        try:
            icon = getattr(self, "_tray_icon", None)
            if icon is not None:
                try: icon.stop()
                except: pass
                try: icon.visible = False
                except: pass
        except: pass
        self._tray_icon = None
        self._tray_thread = None

    def _tray_show(self):
        try:
            self.deiconify()
            try: self.lift()
            except: pass
            try: self.attributes("-topmost", True)
            except: pass
            try: self.after(300, lambda: self.attributes("-topmost", False))
            except: pass
            try: self.state("normal")
            except: pass
            try: self.focus_force()
            except: pass
        except: pass

    def _tray_hide_to_tray(self):
        # minimize -> hide to tray, keep process alive in background
        if getattr(self, "_exiting", False):
            return False
        # ensure tray exists
        if getattr(self, "_tray_icon", None) is None:
            try: self._tray_start()
            except: pass
        if getattr(self, "_tray_icon", None) is None:
            # no tray available => allow normal minimize
            return False
        try:
            self.withdraw()
            try:
                self._tray_icon.notify("已最小化到托盘", "点击托盘图标可恢复  ·  右键退出可彻底结束")
            except: pass
            return True
        except: pass
        return False

    def _on_unmap(self, event=None):
        try:
            # only react to root window being iconified/minimized
            if event is not None and getattr(event, "widget", None) is not self:
                return
            # check if window is iconified
            if self.state() == "iconic":
                if self._tray_hide_to_tray():
                    return
        except: pass

    def _app_close(self):
        # unified exit: stop downloads, tray, then hard exit so process does not linger
        if getattr(self, "_exiting", False):
            return
        self._exiting = True
        try:
            self._dl_paused = False
            try: self._dl_pause_evt.set()
            except: pass
            ex = getattr(self, "_dl_executor", None)
            if ex is not None:
                try: ex.shutdown(wait=False, cancel_futures=True)
                except: pass
        except: pass
        try: self._tray_stop()
        except: pass
        try: self.destroy()
        except: pass
        try:
            import os as _os
            _os._exit(0)
        except Exception:
            import sys as _sys
            _sys.exit(0)

class LoginDialog(tk.Toplevel):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.title(self.app.tr("login_title"))
        self.geometry("520x440")
        self.resizable(False, False)
        self.transient(app)
        self.grab_set()
        self.configure(bg="#F5F5F5")
        self._sms_cd = 0
        self._build()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    def _build(self):
        tr=self.app.tr
        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        f1 = tk.Frame(nb, bg="white")
        nb.add(f1, text=tr("login_sms_tab"))
        tk.Label(f1, text=tr("login_phone"), bg="white", fg="#333", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(16,2))
        self.var_phone1 = tk.StringVar()
        tk.Entry(f1, textvariable=self.var_phone1, font=("Consolas", 10), bg="white", relief="solid", bd=1).pack(fill=tk.X, padx=16, pady=2, ipady=4)
        row = tk.Frame(f1, bg="white")
        row.pack(fill=tk.X, padx=16, pady=6)
        tk.Label(row, text=tr("login_code"), bg="white", fg="#333", font=("Segoe UI", 9)).pack(anchor="w")
        r2 = tk.Frame(row, bg="white")
        r2.pack(fill=tk.X, pady=2)
        self.var_code = tk.StringVar()
        tk.Entry(r2, textvariable=self.var_code, font=("Consolas", 10), bg="white", relief="solid", bd=1).pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4)
        self.btn_send = tk.Button(r2, text=tr("login_send"), command=self._send_sms, bg="#0AA06E", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", bd=0, padx=10, cursor="hand2", activebackground="#0A8F63")
        self.btn_send.pack(side=tk.LEFT, padx=(8,0))
        tk.Button(f1, text=tr("login_do"), command=self._login_sms, bg="#0AA06E", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", bd=0, pady=6, cursor="hand2", activebackground="#0A8F63").pack(fill=tk.X, padx=16, pady=(16,8))
        tk.Label(f1, text=tr("login_tip"), bg="white", fg="#888", font=("Segoe UI", 8), wraplength=460, justify="left").pack(anchor="w", padx=16)
        f2 = tk.Frame(nb, bg="white")
        nb.add(f2, text=tr("login_pwd_tab"))
        tk.Label(f2, text=tr("login_phone"), bg="white", fg="#333", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(16,2))
        self.var_phone2 = tk.StringVar()
        tk.Entry(f2, textvariable=self.var_phone2, font=("Consolas", 10), bg="white", relief="solid", bd=1).pack(fill=tk.X, padx=16, pady=2, ipady=4)
        tk.Label(f2, text=tr("login_pwd"), bg="white", fg="#333", font=("Segoe UI", 9)).pack(anchor="w", padx=16, pady=(8,2))
        self.var_pwd = tk.StringVar()
        tk.Entry(f2, textvariable=self.var_pwd, show="*", font=("Consolas", 10), bg="white", relief="solid", bd=1).pack(fill=tk.X, padx=16, pady=2, ipady=4)
        tk.Button(f2, text=tr("login_do"), command=self._login_pwd, bg="#0AA06E", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", bd=0, pady=6, cursor="hand2", activebackground="#0A8F63").pack(fill=tk.X, padx=16, pady=(16,8))
        tk.Label(f2, text=tr("login_tip"), bg="white", fg="#888", font=("Segoe UI", 8), wraplength=460, justify="left").pack(anchor="w", padx=16)
        f3 = tk.Frame(nb, bg="white")
        nb.add(f3, text=tr("login_import_tab"))
        tk.Label(f3, text=tr("login_import_hint"), bg="white", fg="#555", font=("Segoe UI", 8), wraplength=460, justify="left").pack(anchor="w", padx=16, pady=(16,6))
        self.lbl_import_status = tk.Label(f3, text="", bg="white", fg="#0AA06E", font=("Segoe UI", 8))
        self.lbl_import_status.pack(anchor="w", padx=16, pady=2)
        tk.Button(f3, text=tr("login_import_btn"), command=self._import_accounts, bg="#0AA06E", fg="white", font=("Segoe UI", 10, "bold"), relief="flat", bd=0, pady=6, cursor="hand2", activebackground="#0A8F63").pack(fill=tk.X, padx=16, pady=(8,8))
        tip = tk.Label(self, text=tr("login_tip"), bg="#F5F5F5", fg="#888", font=("Segoe UI", 8), wraplength=500, justify="left")
        tip.pack(pady=(0,8), padx=10)
        try: self.after(150, lambda: self.var_phone1.focus_set())
        except: pass

    def _import_accounts(self):
        tr=self.app.tr
        path=filedialog.askopenfilename(title=tr("login_import_btn"), filetypes=[("Text/CSV","*.txt;*.csv"),("All","*.*")])
        if not path:
            return
        try:
            text=pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
        except:
            try:
                text=pathlib.Path(path).read_text(encoding="gbk", errors="replace")
            except Exception as e:
                messagebox.showerror("Import", str(e)); return
        lines=[l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
        pairs=[]
        for l in lines:
            if l.lower().startswith("phone"):
                continue
            parts=None
            if "," in l:
                parts=[x.strip() for x in l.split(",",1)]
            elif ";" in l:
                parts=[x.strip() for x in l.split(";",1)]
            elif "\t" in l:
                parts=[x.strip() for x in l.split("\t",1)]
            else:
                parts=l.split()
            if len(parts)>=2 and parts[0] and parts[1]:
                pairs.append((parts[0].strip(), parts[1].strip()))
        if not pairs:
            messagebox.showwarning("Import", tr("login_import_hint")); return
        self.lbl_import_status.config(text=tr("login_importing") + f" 0/{len(pairs)}")
        self.update_idletasks()
        def work():
            ok=fail=0
            last_token=None
            from core.auth import login_by_password
            for idx,(phone,pwd) in enumerate(pairs,1):
                self.after(0, lambda i=idx: self.lbl_import_status.config(text=tr("login_importing")+f" {i}/{len(pairs)}"))
                try:
                    j, dec = login_by_password(phone.strip(), pwd.strip())
                    token=self._extract_token(j, dec)
                    code=str(j.get("_code") or "")
                    if token and code=="0000":
                        ok+=1; last_token=token
                        self.after(0, lambda t=token: (self.app.var_token.set(t), self.app.save_token()))
                        self.app.log(f"import ok {phone}")
                    else:
                        fail+=1; self.app.log(f"import fail {phone}: {j.get('_desc')} code={code}")
                except Exception as e:
                    fail+=1; self.app.log(f"import error {phone}: {e}")
                import time as _ti; _ti.sleep(0.35)
            def done():
                msg=tr("login_batch_done").format(ok=ok, fail=fail)
                self.lbl_import_status.config(text=msg)
                self.app.log(msg)
                messagebox.showinfo("Import", msg)
                if last_token:
                    try: self.app.var_token.set(last_token); self.app.save_token()
                    except: pass
                    pending=getattr(self.app, "_pending_dir_id", None)
                    if pending:
                        try:
                            import threading as _th; _th.Thread(target=lambda: self.app.do_share_list_dir(pending), daemon=True).start()
                        except: pass
            self.after(0, done)
        import threading; threading.Thread(target=work, daemon=True).start()
    def _valid_phone(self, p):
        import re
        return bool(re.match(r"^1[3456789]\d{9}$", p.strip()))
    def _extract_token(self, j, dec):
        cand=None
        if isinstance(dec, dict):
            cand=dec.get("access_token") or dec.get("accessToken") or dec.get("token") or dec.get("accessTokenValue")
            if not cand and isinstance(dec.get("data"), dict):
                cand=dec["data"].get("access_token") or dec["data"].get("accessToken") or dec["data"].get("token")
            if not cand and isinstance(dec.get("DATA"), dict):
                cand=dec["DATA"].get("access_token") or dec["DATA"].get("accessToken")
        if not cand and isinstance(j, dict):
            for k in ("access_token","accessToken","token"):
                if k in j and isinstance(j[k], str) and len(j[k])>20:
                    cand=j[k]; break
            if not cand:
                d=j.get("DATA")
                if isinstance(d, dict):
                    cand=d.get("access_token") or d.get("accessToken")
                elif isinstance(d, str) and len(d)>20:
                    cand=d
            if not cand and isinstance(j.get("_decrypted"), dict):
                dd=j["_decrypted"]
                cand=dd.get("access_token") or dd.get("accessToken") or dd.get("token")
        if isinstance(cand, str):
            cand=cand.strip()
        return cand
    def _on_close(self):
        try: self.grab_release()
        except: pass
        self.destroy()
    def _tick(self):
        if self._sms_cd <= 0:
            try: self.btn_send.config(state="normal", text=self.app.tr("login_send"))
            except: pass
            return
        try: self.btn_send.config(text=f"{self._sms_cd}s")
        except: pass
        self._sms_cd -= 1
        self.after(1000, self._tick)
    def _send_sms(self):
        phone=self.var_phone1.get().strip()
        if not self._valid_phone(phone):
            messagebox.showwarning("Tip", "Enter valid phone"); return
        self.btn_send.config(state="disabled")
        self.app.log(f"send sms -> {phone}")
        def work():
            try:
                from core.auth import send_sms as _send
                j=_send(phone)
                code=str(j.get("_code") or j.get("RSP",{}).get("RSP_CODE") or j.get("RSP_CODE") or "")
                desc=str(j.get("_desc") or j.get("RSP",{}).get("RSP_DESC") or j.get("RSP_DESC") or j.get("msg") or "")
                if code=="0000" or "Success" in desc or j.get("success"):
                    self.after(0, lambda: messagebox.showinfo("Sent", "Code sent, check SMS"))
                    self._sms_cd=60; self.after(0, self._tick)
                else:
                    self.after(0, lambda: self.btn_send.config(state="normal"))
                    self.after(0, lambda: messagebox.showerror("Send failed", desc or str(j)[:600]))
                    self.app.log(f"send sms fail: {j}")
            except Exception as e:
                self.after(0, lambda: self.btn_send.config(state="normal"))
                self.after(0, lambda: messagebox.showerror("Send failed", str(e)))
                self.app.log(f"send sms error: {e}")
        import threading; threading.Thread(target=work, daemon=True).start()
    def _login_sms(self):
        phone=self.var_phone1.get().strip(); code=self.var_code.get().strip()
        if not self._valid_phone(phone):
            messagebox.showwarning("Tip", "Enter valid phone"); return
        if not code:
            messagebox.showwarning("Tip", "Enter SMS code"); return
        self.app.log(f"sms login {phone}")
        def work():
            try:
                from core.auth import login_by_sms
                j, dec = login_by_sms(phone, code)
                token=self._extract_token(j, dec)
                code2=str(j.get("_code") or ""); desc=str(j.get("_desc") or "")
                if token and code2=="0000":
                    def ok():
                        self.app.var_token.set(token); self.app.save_token()
                        self.app.log("Login OK, token auto-saved")
                        # auto-retry pending dir if any
                        pending = getattr(self.app, "_pending_dir_id", None)
                        try: self.grab_release()
                        except: pass
                        self.destroy(); messagebox.showinfo("Login OK", "Token saved, retrying folder...")
                        if pending:
                            try:
                                import threading
                                threading.Thread(target=lambda: self.app.do_share_list_dir(pending), daemon=True).start()
                            except: pass
                    self.after(0, ok)
                else:
                    self.after(0, lambda: messagebox.showerror("Login failed", desc or f"code={code2} {str(dec)[:600]}"))
                    self.app.log(f"login sms fail: code={code2} desc={desc} dec={dec} j={j}")
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Login failed", str(e)))
                self.app.log(f"login sms error: {e}")
        import threading; threading.Thread(target=work, daemon=True).start()
    def _login_pwd(self):
        phone=self.var_phone2.get().strip(); pwd=self.var_pwd.get().strip()
        if not self._valid_phone(phone):
            messagebox.showwarning("Tip", "Enter valid phone"); return
        if not pwd:
            messagebox.showwarning("Tip", "Enter password"); return
        self.app.log(f"pwd login {phone}")
        def work():
            try:
                from core.auth import login_by_password
                j, dec = login_by_password(phone, pwd)
                token=self._extract_token(j, dec)
                code2=str(j.get("_code") or ""); desc=str(j.get("_desc") or "")
                if token and code2=="0000":
                    def ok():
                        self.app.var_token.set(token); self.app.save_token()
                        self.app.log("Login OK, token auto-saved")
                        try: self.grab_release()
                        except: pass
                        self.destroy(); messagebox.showinfo("Login OK", "Token saved, retrying folder...")
                        if getattr(self.app, "_pending_dir_id", None):
                            try:
                                import threading
                                threading.Thread(target=lambda: self.app.do_share_list_dir(getattr(self.app, "_pending_dir_id")), daemon=True).start()
                            except: pass
                    self.after(0, ok)
                else:
                    self.after(0, lambda: messagebox.showerror("Login failed", desc or f"code={code2} {str(dec)[:600]}"))
                    self.app.log(f"login pwd fail: code={code2} desc={desc} dec={dec} j={j}")
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Login failed", str(e)))
                self.app.log(f"login pwd error: {e}")
        import threading; threading.Thread(target=work, daemon=True).start()

if __name__=="__main__":
    app=App()
    try:
        app._tray_start()
    except Exception:
        pass
    try:
        app.mainloop()
    finally:
        try:
            app._tray_stop()
        except Exception:
            pass
        try:
            import os as _os
            _os._exit(0)
        except Exception:
            import sys as _sys
            _sys.exit(0)
