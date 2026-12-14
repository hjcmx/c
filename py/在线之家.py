import re, json, base64, hashlib, time
try:
    import requests as _requests
except Exception:
    _requests = None


class Spider:
    _CATS = [("1", "电影"), ("2", "电视剧"), ("3", "纪录片"), ("4", "动漫"), ("5", "综艺"), ("6", "动作"), ("7", "喜剧"), ("8", "爱情"), ("9", "科幻"), ("10", "恐怖"), ("11", "剧情"), ("12", "战争"), ("13", "国产剧"), ("14", "港台剧"), ("15", "日韩剧"), ("16", "海外剧"), ("24", "国产动漫"), ("25", "日韩动漫"), ("26", "港台动漫"), ("27", "欧美动漫")]
    _FAMILY = {"1": "movie", "6": "movie", "7": "movie", "8": "movie", "9": "movie", "10": "movie", "11": "movie", "12": "movie", "2": "tv", "13": "tv", "14": "tv", "15": "tv", "16": "tv", "3": "doc", "4": "anime", "24": "anime", "25": "anime", "26": "anime", "27": "anime", "5": "variety"}
    _GROUP_NAME = {"type": "类型", "plot": "剧情", "area": "地区", "year": "年份", "lang": "语言", "sort": "排序"}
    _GROUP_ORDER = ["type", "plot", "area", "year", "lang", "sort"]
    _SALT = "RY7e48naFXPsLJC"
    _API = "https://hd.ticktockwow.com/smartplay-cache/api/webvideo_ty.php"
    _RCON = [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]
    _FILTERS = {
        "movie": {
            "type": [("全部", "1"), ("动作", "6"), ("喜剧", "7"), ("爱情", "8"), ("科幻", "9"), ("恐怖", "10"), ("剧情", "11"), ("战争", "12")],
            "plot": [("全部", ""), ("爱情", "爱情"), ("奇幻", "奇幻"), ("喜剧", "喜剧"), ("动作", "动作"), ("科幻", "科幻"), ("武侠", "武侠"), ("冒险", "冒险"), ("惊悚", "惊悚"), ("恐怖", "恐怖"), ("犯罪", "犯罪"), ("动画", "动画"), ("剧情", "剧情"), ("悬疑", "悬疑"), ("战争", "战争"), ("家庭", "家庭"), ("运动", "运动"), ("灾难", "灾难"), ("传记", "传记"), ("历史", "历史"), ("短片", "短片"), ("西部", "西部"), ("纪录片", "纪录片"), ("歌舞", "歌舞"), ("古装", "古装"), ("音乐", "音乐"), ("剧情片", "剧情片"), ("儿童", "儿童"), ("真人秀", "真人秀")],
            "area": [("全部", ""), ("大陆", "大陆"), ("香港", "香港"), ("台湾", "台湾"), ("日本", "日本"), ("美国", "美国"), ("英国", "英国"), ("韩国", "韩国"), ("西班牙", "西班牙"), ("泰国", "泰国"), ("法国", "法国"), ("丹麦", "丹麦"), ("智利", "智利"), ("土耳其", "土耳其"), ("德国", "德国"), ("瑞典", "瑞典"), ("印度", "印度"), ("新西兰", "新西兰"), ("爱尔兰", "爱尔兰"), ("比利时", "比利时"), ("希腊", "希腊"), ("澳大利亚", "澳大利亚"), ("芬兰", "芬兰"), ("巴西", "巴西"), ("俄罗斯", "俄罗斯"), ("加拿大", "加拿大"), ("意大利", "意大利"), ("其它", "其它")],
            "year": [("全部", ""), ("2026", "2026"), ("2025", "2025"), ("2024", "2024"), ("2023", "2023"), ("2022", "2022"), ("2021", "2021"), ("2020", "2020"), ("2019", "2019"), ("2018", "2018"), ("2017", "2017"), ("2016", "2016"), ("2015", "2015"), ("2014", "2014"), ("2013", "2013"), ("2012", "2012"), ("2011", "2011")],
            "lang": [("全部", ""), ("国语", "国语"), ("粤语", "粤语"), ("日语", "日语"), ("英语", "英语"), ("韩语", "韩语"), ("夏威夷语", "夏威夷语"), ("法语", "法语"), ("德语", "德语"), ("丹麦语", "丹麦语"), ("西班牙语", "西班牙语"), ("耳其语", "耳其语"), ("印地语", "印地语"), ("芬兰语", "芬兰语"), ("四川乐山话", "四川乐山话"), ("俄语", "俄语"), ("意大利语", "意大利语"), ("汉语普通话", "汉语普通话"), ("闽南语", "闽南语"), ("其它", "其它")],
            "sort": [("时间", "time"), ("人气", "hits"), ("评分", "score")],
        },
        "tv": {
            "type": [("全部", "2"), ("国产剧", "13"), ("港台剧", "14"), ("日韩剧", "15"), ("海外剧", "16")],
            "plot": [("全部", ""), ("喜剧", "喜剧"), ("科幻", "科幻"), ("悬疑", "悬疑"), ("欧美", "欧美"), ("剧情", "剧情"), ("奇幻", "奇幻"), ("古装", "古装"), ("动作", "动作"), ("犯罪", "犯罪"), ("冒险", "冒险"), ("惊悚", "惊悚"), ("恐怖", "恐怖"), ("历史", "历史"), ("爱情", "爱情"), ("音乐", "音乐"), ("家庭", "家庭"), ("国产", "国产"), ("运动", "运动"), ("动画", "动画"), ("西部", "西部"), ("战争", "战争"), ("传记", "传记"), ("灾难", "灾难"), ("纪录片", "纪录片"), ("短片", "短片"), ("海外", "海外"), ("真人秀", "真人秀")],
            "area": [("全部", ""), ("美国", "美国"), ("韩国", "韩国"), ("英国", "英国"), ("日本", "日本"), ("大陆", "大陆"), ("台湾", "台湾"), ("德国", "德国"), ("哥伦比亚", "哥伦比亚"), ("意大利", "意大利"), ("西班牙", "西班牙"), ("丹麦", "丹麦"), ("挪威", "挪威"), ("法国", "法国"), ("香港", "香港"), ("泰国", "泰国"), ("其它", "其它")],
            "year": [("全部", ""), ("2026", "2026"), ("2025", "2025"), ("2024", "2024"), ("2023", "2023"), ("2022", "2022"), ("2021", "2021"), ("2020", "2020"), ("2019", "2019"), ("2018", "2018"), ("2017", "2017"), ("2016", "2016"), ("2015", "2015"), ("2014", "2014"), ("2013", "2013"), ("2012", "2012"), ("2011", "2011")],
            "lang": [("全部", ""), ("英语", "英语"), ("韩语", "韩语"), ("日语", "日语"), ("国语", "国语"), ("德语", "德语"), ("西班牙语", "西班牙语"), ("意大利语", "意大利语"), ("那不勒", "那不勒"), ("挪威语", "挪威语"), ("其它", "其它")],
            "sort": [("时间", "time"), ("人气", "hits"), ("评分", "score")],
        },
        "doc": {
            "plot": [("全部", ""), ("科幻", "科幻"), ("纪录片", "纪录片"), ("欧美", "欧美"), ("犯罪", "犯罪"), ("记录", "记录"), ("喜剧", "喜剧"), ("真人秀", "真人秀"), ("音乐", "音乐"), ("歌舞", "歌舞"), ("动画", "动画"), ("历史", "历史"), ("传记", "传记"), ("悬疑", "悬疑"), ("运动", "运动"), ("短片", "短片"), ("剧情", "剧情"), ("家庭", "家庭"), ("冒险", "冒险"), ("灾难", "灾难")],
            "area": [("全部", ""), ("大陆", "大陆"), ("英国", "英国"), ("日本", "日本"), ("韩国", "韩国"), ("美国", "美国"), ("其它", "其它")],
            "year": [("全部", ""), ("2026", "2026"), ("2025", "2025"), ("2024", "2024"), ("2023", "2023"), ("2022", "2022"), ("2021", "2021"), ("2020", "2020"), ("2019", "2019"), ("2018", "2018"), ("2017", "2017"), ("2016", "2016"), ("2015", "2015"), ("2014", "2014"), ("2013", "2013"), ("2012", "2012"), ("2011", "2011"), ("2010", "2010")],
            "lang": [("全部", ""), ("国语", "国语"), ("英语", "英语"), ("粤语", "粤语"), ("闽南语", "闽南语"), ("韩语", "韩语"), ("日语", "日语"), ("其它", "其它")],
            "sort": [("时间", "time"), ("人气", "hits"), ("评分", "score")],
        },
        "anime": {
            "type": [("全部", "4"), ("国产动漫", "24"), ("日韩动漫", "25"), ("港台动漫", "26"), ("欧美动漫", "27")],
            "plot": [("全部", ""), ("动画", "动画"), ("日韩动漫", "日韩动漫"), ("喜剧", "喜剧"), ("剧情", "剧情"), ("科幻", "科幻"), ("家庭", "家庭"), ("奇幻", "奇幻"), ("冒险", "冒险"), ("欧美动漫", "欧美动漫"), ("动作", "动作"), ("悬疑", "悬疑"), ("犯罪", "犯罪"), ("爱情", "爱情"), ("惊悚", "惊悚"), ("灾难", "灾难"), ("音乐", "音乐"), ("恐怖", "恐怖"), ("战争", "战争"), ("运动", "运动"), ("歌舞", "歌舞"), ("古装", "古装"), ("历史", "历史"), ("短片", "短片"), ("国产动漫", "国产动漫"), ("战斗", "战斗")],
            "area": [("全部", ""), ("大陆", "大陆"), ("日本", "日本"), ("美国", "美国"), ("韩国", "韩国"), ("西班牙", "西班牙"), ("其它", "其它")],
            "year": [("全部", ""), ("2026", "2026"), ("2025", "2025"), ("2024", "2024"), ("2023", "2023"), ("2022", "2022"), ("2021", "2021"), ("2020", "2020"), ("2019", "2019"), ("2018", "2018"), ("2017", "2017"), ("2016", "2016"), ("2015", "2015"), ("2014", "2014"), ("2013", "2013"), ("2012", "2012"), ("2011", "2011")],
            "lang": [("全部", ""), ("日语", "日语"), ("英语", "英语"), ("国语", "国语"), ("韩语", "韩语"), ("其它", "其它")],
            "sort": [("时间", "time"), ("人气", "hits"), ("评分", "score")],
        },
        "variety": {
            "type": [("全部", "5"), ("日韩综艺", "20"), ("欧美综艺", "21")],
            "year": [("全部", ""), ("2026", "2026"), ("2025", "2025"), ("2024", "2024"), ("2023", "2023"), ("2022", "2022"), ("2021", "2021"), ("2020", "2020"), ("2019", "2019"), ("2018", "2018"), ("2017", "2017"), ("2016", "2016"), ("2015", "2015"), ("2014", "2014"), ("2013", "2013"), ("2012", "2012"), ("2011", "2011")],
            "sort": [("时间", "time"), ("人气", "hits"), ("评分", "score")],
        },
    }
    _SBOX = [
        0x63, 0x7c, 0x77, 0x7b, 0xf2, 0x6b, 0x6f, 0xc5, 0x30, 0x01, 0x67, 0x2b, 0xfe, 0xd7, 0xab, 0x76,
        0xca, 0x82, 0xc9, 0x7d, 0xfa, 0x59, 0x47, 0xf0, 0xad, 0xd4, 0xa2, 0xaf, 0x9c, 0xa4, 0x72, 0xc0,
        0xb7, 0xfd, 0x93, 0x26, 0x36, 0x3f, 0xf7, 0xcc, 0x34, 0xa5, 0xe5, 0xf1, 0x71, 0xd8, 0x31, 0x15,
        0x04, 0xc7, 0x23, 0xc3, 0x18, 0x96, 0x05, 0x9a, 0x07, 0x12, 0x80, 0xe2, 0xeb, 0x27, 0xb2, 0x75,
        0x09, 0x83, 0x2c, 0x1a, 0x1b, 0x6e, 0x5a, 0xa0, 0x52, 0x3b, 0xd6, 0xb3, 0x29, 0xe3, 0x2f, 0x84,
        0x53, 0xd1, 0x00, 0xed, 0x20, 0xfc, 0xb1, 0x5b, 0x6a, 0xcb, 0xbe, 0x39, 0x4a, 0x4c, 0x58, 0xcf,
        0xd0, 0xef, 0xaa, 0xfb, 0x43, 0x4d, 0x33, 0x85, 0x45, 0xf9, 0x02, 0x7f, 0x50, 0x3c, 0x9f, 0xa8,
        0x51, 0xa3, 0x40, 0x8f, 0x92, 0x9d, 0x38, 0xf5, 0xbc, 0xb6, 0xda, 0x21, 0x10, 0xff, 0xf3, 0xd2,
        0xcd, 0x0c, 0x13, 0xec, 0x5f, 0x97, 0x44, 0x17, 0xc4, 0xa7, 0x7e, 0x3d, 0x64, 0x5d, 0x19, 0x73,
        0x60, 0x81, 0x4f, 0xdc, 0x22, 0x2a, 0x90, 0x88, 0x46, 0xee, 0xb8, 0x14, 0xde, 0x5e, 0x0b, 0xdb,
        0xe0, 0x32, 0x3a, 0x0a, 0x49, 0x06, 0x24, 0x5c, 0xc2, 0xd3, 0xac, 0x62, 0x91, 0x95, 0xe4, 0x79,
        0xe7, 0xc8, 0x37, 0x6d, 0x8d, 0xd5, 0x4e, 0xa9, 0x6c, 0x56, 0xf4, 0xea, 0x65, 0x7a, 0xae, 0x08,
        0xba, 0x78, 0x25, 0x2e, 0x1c, 0xa6, 0xb4, 0xc6, 0xe8, 0xdd, 0x74, 0x1f, 0x4b, 0xbd, 0x8b, 0x8a,
        0x70, 0x3e, 0xb5, 0x66, 0x48, 0x03, 0xf6, 0x0e, 0x61, 0x35, 0x57, 0xb9, 0x86, 0xc1, 0x1d, 0x9e,
        0xe1, 0xf8, 0x98, 0x11, 0x69, 0xd9, 0x8e, 0x94, 0x9b, 0x1e, 0x87, 0xe9, 0xce, 0x55, 0x28, 0xdf,
        0x8c, 0xa1, 0x89, 0x0d, 0xbf, 0xe6, 0x42, 0x68, 0x41, 0x99, 0x2d, 0x0f, 0xb0, 0x54, 0xbb, 0x16,
    ]
    _INV_SBOX = [
        0x52, 0x09, 0x6a, 0xd5, 0x30, 0x36, 0xa5, 0x38, 0xbf, 0x40, 0xa3, 0x9e, 0x81, 0xf3, 0xd7, 0xfb,
        0x7c, 0xe3, 0x39, 0x82, 0x9b, 0x2f, 0xff, 0x87, 0x34, 0x8e, 0x43, 0x44, 0xc4, 0xde, 0xe9, 0xcb,
        0x54, 0x7b, 0x94, 0x32, 0xa6, 0xc2, 0x23, 0x3d, 0xee, 0x4c, 0x95, 0x0b, 0x42, 0xfa, 0xc3, 0x4e,
        0x08, 0x2e, 0xa1, 0x66, 0x28, 0xd9, 0x24, 0xb2, 0x76, 0x5b, 0xa2, 0x49, 0x6d, 0x8b, 0xd1, 0x25,
        0x72, 0xf8, 0xf6, 0x64, 0x86, 0x68, 0x98, 0x16, 0xd4, 0xa4, 0x5c, 0xcc, 0x5d, 0x65, 0xb6, 0x92,
        0x6c, 0x70, 0x48, 0x50, 0xfd, 0xed, 0xb9, 0xda, 0x5e, 0x15, 0x46, 0x57, 0xa7, 0x8d, 0x9d, 0x84,
        0x90, 0xd8, 0xab, 0x00, 0x8c, 0xbc, 0xd3, 0x0a, 0xf7, 0xe4, 0x58, 0x05, 0xb8, 0xb3, 0x45, 0x06,
        0xd0, 0x2c, 0x1e, 0x8f, 0xca, 0x3f, 0x0f, 0x02, 0xc1, 0xaf, 0xbd, 0x03, 0x01, 0x13, 0x8a, 0x6b,
        0x3a, 0x91, 0x11, 0x41, 0x4f, 0x67, 0xdc, 0xea, 0x97, 0xf2, 0xcf, 0xce, 0xf0, 0xb4, 0xe6, 0x73,
        0x96, 0xac, 0x74, 0x22, 0xe7, 0xad, 0x35, 0x85, 0xe2, 0xf9, 0x37, 0xe8, 0x1c, 0x75, 0xdf, 0x6e,
        0x47, 0xf1, 0x1a, 0x71, 0x1d, 0x29, 0xc5, 0x89, 0x6f, 0xb7, 0x62, 0x0e, 0xaa, 0x18, 0xbe, 0x1b,
        0xfc, 0x56, 0x3e, 0x4b, 0xc6, 0xd2, 0x79, 0x20, 0x9a, 0xdb, 0xc0, 0xfe, 0x78, 0xcd, 0x5a, 0xf4,
        0x1f, 0xdd, 0xa8, 0x33, 0x88, 0x07, 0xc7, 0x31, 0xb1, 0x12, 0x10, 0x59, 0x27, 0x80, 0xec, 0x5f,
        0x60, 0x51, 0x7f, 0xa9, 0x19, 0xb5, 0x4a, 0x0d, 0x2d, 0xe5, 0x7a, 0x9f, 0x93, 0xc9, 0x9c, 0xef,
        0xa0, 0xe0, 0x3b, 0x4d, 0xae, 0x2a, 0xf5, 0xb0, 0xc8, 0xeb, 0xbb, 0x3c, 0x83, 0x53, 0x99, 0x61,
        0x17, 0x2b, 0x04, 0x7e, 0xba, 0x77, 0xd6, 0x26, 0xe1, 0x69, 0x14, 0x63, 0x55, 0x21, 0x0c, 0x7d,
    ]


    def __init__(self):
        self.site = "https://www.zxzj.one"
        self.name = "在线之家"
        self.header = {
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-S9080) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Referer": self.site,
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        self.s = self.session = self.sess = _requests.Session() if _requests else None
        self._extend = {}
        self._home = None

    def getName(self):
        return self.name

    def getDependence(self):
        return []

    def manualVideoCheck(self):
        return False

    def isVideoFormat(self, url):
        if not url:
            return False
        u = str(url).lower()
        return u.endswith((".m3u8", ".mp4", ".flv", ".mkv", ".ts", ".avi")) or "m3u8" in u

    def destroy(self):
        pass

    def action(self, action):
        return {}

    def getProxyUrl(self):
        return "http://127.0.0.1:9978/proxy?do=py"

    def _get(self, url, referer=None):
        h = dict(self.header)
        if referer:
            h["Referer"] = referer
        if self.s is not None:
            try:
                r = self.s.get(url, headers=h, timeout=15, allow_redirects=True)
                if r.status_code < 400:
                    return r.content.decode("utf-8", "ignore")
            except Exception:
                pass
        try:
            import urllib.request
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.read().decode("utf-8", "ignore")
        except Exception:
            return ""

    def _post_json(self, url, data, referer=None):
        body = json.dumps(data).encode("utf-8")
        h = {"User-Agent": self.header["User-Agent"], "Content-Type": "application/json", "Accept": "application/json"}
        if referer:
            h["Referer"] = referer
            h["Origin"] = "https://www.zxzj.one"
        if self.s is not None:
            try:
                r = self.s.post(url, data=body, headers=h, timeout=25)
                if r.status_code < 400:
                    return r.content.decode("utf-8", "ignore")
            except Exception:
                pass
        try:
            import urllib.request
            req = urllib.request.Request(url, data=body, headers=h, method="POST")
            with urllib.request.urlopen(req, timeout=25) as resp:
                return resp.read().decode("utf-8", "ignore")
        except Exception:
            return ""

    def _u(self, u):
        if not u:
            return u
        u = u.strip()
        if u.startswith("//"):
            return "https:" + u
        if u.startswith("http"):
            return u
        if u.startswith("/"):
            return self.site + u
        return self.site.rstrip("/") + "/" + u.lstrip("/")

    def _clean(self, s):
        if not s:
            return ""
        import html as _html
        s = _html.unescape(s)
        s = re.sub(r"<[^>]+>", "", s)
        return s.replace("\xa0", " ").strip()

    def _gmul(self, a, b):
        r = 0
        while b:
            if b & 1:
                r ^= a
            a = ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else (a << 1) & 0xFF
            b >>= 1
        return r

    def _aes_expand(self, key):
        w = [list(key[i * 4:(i + 1) * 4]) for i in range(4)]
        for i in range(4, 44):
            t = list(w[i - 1])
            if i % 4 == 0:
                t = t[1:] + t[:1]
                t = [self._SBOX[b] for b in t]
                t[0] ^= self._RCON[i // 4 - 1]
            w.append([w[i - 4][j] ^ t[j] for j in range(4)])
        return w

    def _aes_decrypt(self, key, iv, data):
        w = self._aes_expand(key)
        out = bytearray()
        prev = iv
        for off in range(0, len(data), 16):
            block = data[off:off + 16]
            st = [[block[c * 4 + r] for c in range(4)] for r in range(4)]
            for c in range(4):
                for r in range(4):
                    st[r][c] ^= w[40 + c][r]
            for rnd in range(9, 0, -1):
                for r in range(1, 4):
                    st[r] = st[r][-r:] + st[r][:-r]
                for r in range(4):
                    for c in range(4):
                        st[r][c] = self._INV_SBOX[st[r][c]]
                for c in range(4):
                    for r in range(4):
                        st[r][c] ^= w[rnd * 4 + c][r]
                for c in range(4):
                    a = [st[r][c] for r in range(4)]
                    st[0][c] = self._gmul(a[0], 14) ^ self._gmul(a[1], 11) ^ self._gmul(a[2], 13) ^ self._gmul(a[3], 9)
                    st[1][c] = self._gmul(a[0], 9) ^ self._gmul(a[1], 14) ^ self._gmul(a[2], 11) ^ self._gmul(a[3], 13)
                    st[2][c] = self._gmul(a[0], 13) ^ self._gmul(a[1], 9) ^ self._gmul(a[2], 14) ^ self._gmul(a[3], 11)
                    st[3][c] = self._gmul(a[0], 11) ^ self._gmul(a[1], 13) ^ self._gmul(a[2], 9) ^ self._gmul(a[3], 14)
            for r in range(1, 4):
                st[r] = st[r][-r:] + st[r][:-r]
            for r in range(4):
                for c in range(4):
                    st[r][c] = self._INV_SBOX[st[r][c]]
            for c in range(4):
                for r in range(4):
                    st[r][c] ^= w[c][r]
            out += bytes(st[r][c] ^ prev[c * 4 + r] for c in range(4) for r in range(4))
            prev = block
        if out:
            pad = out[-1]
            if 1 <= pad <= 16 and out[-pad:] == bytes([pad]) * pad:
                out = out[:-pad]
        return bytes(out)

    def _play_decrypt(self, ts, ct_b64):
        try:
            md5hex = hashlib.md5((str(ts) + self._SALT).encode("utf-8")).hexdigest()
            key = md5hex[16:].encode("utf-8")
            iv = md5hex[:16].encode("utf-8")
            raw = base64.b64decode(ct_b64)
            return self._aes_decrypt(key, iv, raw).decode("utf-8", "replace").strip()
        except Exception:
            return ""

    def _cards(self, html):
        out = []
        seen = set()
        for m in re.finditer(r'<a class="stui-vodlist__thumb[^"]*"[^>]*>[\s\S]*?</a>', html):
            block = m.group(0)
            hm = re.search(r'href="([^"]+)"', block)
            tm = re.search(r'title="([^"]+)"', block)
            if not (hm and tm):
                continue
            vid = self._u(hm.group(1))
            if vid in seen:
                continue
            seen.add(vid)
            pm = re.search(r'data-original="([^"]+)"', block) or re.search(r'src="([^"]+)"', block)
            rm = re.search(r'<span class="pic-text[^"]*">([^<]*)</span>', block)
            out.append({"vod_id": vid, "vod_name": self._clean(tm.group(1)), "vod_pic": self._u(self._clean(pm.group(1))) if pm else "", "vod_remarks": self._clean(rm.group(1)) if rm else ""})
        return out

    def _pagecount(self, html):
        m = re.search(r'class="active num"><a>(\d+)/(\d+)</a>', html)
        if m:
            try:
                return int(m.group(2))
            except Exception:
                pass
        return 1

    def _tid_num(self, tid):
        t = str(tid or "")
        m = re.search(r"(\d+)", t)
        return m.group(1) if m else t

    def _show_url(self, tid, pg, f):
        try:
            from urllib.parse import quote
        except Exception:
            quote = lambda s: s
        area = quote(str(f.get("area", "") or ""), safe="")
        sort = str(f.get("sort", "") or "")
        plot = quote(str(f.get("plot", "") or ""), safe="")
        lang = quote(str(f.get("lang", "") or ""), safe="")
        year = str(f.get("year", "") or "")
        segs = [area, sort, plot, lang, "", "", "", str(pg), "", "", year]
        return self.site + "/show/" + str(tid) + "-" + "-".join(segs) + ".html"

    def _filters_for(self, tid):
        fam = self._FAMILY.get(str(tid), "movie")
        table = self._FILTERS.get(fam, {})
        out = []
        for gk in self._GROUP_ORDER:
            opts = table.get(gk)
            if not opts:
                continue
            out.append({"key": gk, "name": self._GROUP_NAME.get(gk, gk), "value": [{"n": n, "v": v} for n, v in opts]})
        return out

    def init(self, extend=""):
        self._extend = {}
        if isinstance(extend, dict):
            self._extend = extend
        elif isinstance(extend, str) and extend.strip():
            try:
                e = json.loads(extend)
                if isinstance(e, dict):
                    self._extend = e
            except Exception:
                pass

    def homeContent(self, filter=None):
        if self._home is None:
            self._home = self._get(self.site)
        html = self._home or ""
        cats = []
        filters = {}
        for tid, name in self._CATS:
            url = self.site + "/list/" + tid + ".html"
            cats.append({"type_id": url, "type_name": name})
            filters[url] = self._filters_for(tid)
        vod_list = []
        m = re.search(r'<ul class="stui-vodlist clearfix">([\s\S]*?)</ul>', html)
        if m:
            vod_list = self._cards(m.group(1))
        if not vod_list:
            vod_list = self._cards(html)[:24]
        return {"class": cats, "filters": filters, "list": vod_list}

    def homeVideoContent(self):
        return {"list": self.homeContent().get("list", [])}

    def categoryContent(self, tid, pg=1, filter=None, extend=None):
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        tid_num = self._tid_num(tid)
        f = filter if isinstance(filter, dict) else {}
        if f:
            eff = str(f.get("type", "") or tid_num)
            url = self._show_url(eff, pg, f)
        else:
            url = self.site + "/list/" + tid_num + "-" + str(pg) + ".html"
        html = self._get(url)
        if not html:
            return {"list": [], "page": pg, "pagecount": 1, "limit": 12, "total": 0}
        vod_list = self._cards(html)
        pc = self._pagecount(html)
        if pc < pg:
            pc = pg
        return {"list": vod_list, "page": pg, "pagecount": pc, "limit": 12, "total": pc * 12}

    def detailContent(self, ids):
        vid = ids
        if isinstance(ids, (list, tuple)):
            vid = ids[0] if ids else ""
        vid = str(vid or "").strip()
        m = re.search(r"/detail/(\d+)\.html", vid)
        did = m.group(1) if m else re.sub(r"\D", "", vid)
        if not did:
            return {"list": []}
        url = self.site + "/detail/" + did + ".html"
        html = self._get(url)
        if not html:
            return {"list": []}
        title = ""
        tm = re.search(r'<h1 class="title">([^<]+)</h1>', html)
        if tm:
            title = self._clean(tm.group(1))
        pic = ""
        im = re.search(r'<img class="lazyload"[^>]*data-original="([^"]+)"', html)
        if im:
            pic = self._u(self._clean(im.group(1)))
        desc = ""
        dm = re.search(r'<span class="detail-content"[^>]*>([\s\S]*?)</span>', html)
        if dm:
            desc = self._clean(dm.group(1))
        vtype = ""
        area = ""
        year = ""
        actor = ""
        director = ""
        for dm2 in re.finditer(r'<p class="data">([^<]*)</p>', html):
            txt = self._clean(dm2.group(1))
            if txt.startswith("类型："):
                rest = txt[3:]
                parts = [p.strip() for p in rest.split("/")]
                for p in parts:
                    if p.startswith("类型："):
                        vtype = p[3:].strip()
                    elif p.startswith("地区："):
                        area = p[3:].strip()
                    elif p.startswith("年份："):
                        year = p[3:].strip()
                if not vtype and parts:
                    vtype = parts[0]
            elif txt.startswith("主演："):
                actor = txt[3:].strip()
            elif txt.startswith("导演："):
                director = txt[3:].strip()
        play_from = []
        play_url = []
        for bm in re.finditer(r'<h3 class="title">([^<]*)</h3>[\s\S]*?<ul class="stui-content__playlist[^"]*"[^>]*>([\s\S]*?)</ul>', html):
            lname = self._clean(bm.group(1))
            if "夸克" in lname:
                continue
            eps = []
            for em in re.finditer(r'<a[^>]*href="([^"]+)"[^>]*>([^<]*)</a>', bm.group(2)):
                ename = self._clean(em.group(2)) or "播放"
                eps.append(ename + "$" + self._u(em.group(1)))
            if not eps:
                continue
            play_from.append(lname or ("线路" + str(len(play_from) + 1)))
            play_url.append("#".join(eps))
        return {"list": [{"vod_id": url, "vod_name": title, "vod_pic": pic, "vod_remarks": year, "vod_actor": actor, "vod_director": director, "vod_area": area, "vod_year": year, "vod_type": vtype, "vod_content": desc, "vod_play_from": "$$$".join(play_from), "vod_play_url": "$$$".join(play_url)}]}

    def searchContent(self, key, quick=False, pg="1"):
        try:
            pg = int(pg)
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        try:
            from urllib.parse import quote
        except Exception:
            quote = lambda s: s
        kw = quote(str(key or ""), safe="")
        if pg == 1:
            url = self.site + "/search/" + "-" * 13 + ".html?wd=" + kw
        else:
            url = self.site + "/search/" + kw + "-" * 10 + str(pg) + "-" * 3 + ".html"
        html = self._get(url)
        if not html:
            return {"list": []}
        vod_list = self._cards(html)
        pc = self._pagecount(html)
        if pc < pg:
            pc = pg
        return {"list": vod_list, "page": pg, "pagecount": pc, "limit": 12, "total": pc * 12}

    def playerContent(self, flag, ids, vipFlags=None):
        url = ids
        if isinstance(ids, (list, tuple)):
            url = ids[0] if ids else ""
        url = str(url or "").strip()
        if not url:
            return {"parse": 0, "url": "", "header": dict(self.header)}
        if not url.startswith("http"):
            url = self._u(url)
        low = url.lower()
        if low.endswith((".m3u8", ".mp4", ".flv", ".mkv", ".ts", ".avi")) or ".m3u8" in low:
            return {"parse": 0, "url": url, "header": dict(self.header)}
        html = self._get(url, referer=self.site)
        if not html:
            return {"parse": 1, "url": url, "header": dict(self.header)}
        o = None
        i = html.find("var player_aaaa=")
        if i >= 0:
            j = html.find("{", i)
            depth = 0
            k = j
            while k < len(html):
                c = html[k]
                if c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            if j >= 0 and k < len(html):
                try:
                    o = json.loads(html[j:k + 1])
                except Exception:
                    o = None
        if not isinstance(o, dict) or not o.get("url"):
            m = re.search(r"(https?://[^\s\"']+\.m3u8[^\s\"']*)", html)
            if m:
                return {"parse": 0, "url": m.group(1), "header": dict(self.header)}
            return {"parse": 1, "url": url, "header": dict(self.header)}
        purl = str(o.get("url") or "").strip()
        if purl.startswith("http"):
            if purl.lower().endswith((".m3u8", ".mp4", ".flv", ".mkv")) or ".m3u8" in purl.lower():
                return {"parse": 0, "url": purl, "header": dict(self.header)}
            return {"parse": 1, "url": purl, "header": dict(self.header)}
        if o.get("encrypt") != 3 or not re.match(r"^[0-9a-fA-F]+$", purl):
            m = re.search(r"(https?://[^\s\"']+\.m3u8[^\s\"']*)", html)
            if m:
                return {"parse": 0, "url": m.group(1), "header": dict(self.header)}
            return {"parse": 1, "url": url, "header": dict(self.header)}
        link_next = str(o.get("link_next") or "").strip()
        art_url = self.site + "/static/player/artplayer/?url=" + purl
        if link_next:
            art_url += "&next=" + self._u(link_next)
        art = self._get(art_url, referer=url)
        if not art:
            return {"parse": 1, "url": url, "header": dict(self.header)}
        def _const(name):
            mm = re.search(r"const " + name + r'\s*=\s*"([^"]*)"', art)
            return mm.group(1) if mm else ""
        vkey = _const("playPageUrl")
        code = _const("secretKeySeed")
        ts = _const("timestamp")
        if not vkey or not code or not ts:
            return {"parse": 1, "url": url, "header": dict(self.header)}
        t = int(time.time())
        sig = hashlib.md5(str(t).encode("utf-8")).hexdigest()
        body = {"vkey": vkey, "code": code, "t": t, "signature": sig}
        resp = self._post_json(self._API, body, referer=art_url)
        if not resp:
            return {"parse": 1, "url": url, "header": dict(self.header)}
        try:
            d = json.loads(resp)
        except Exception:
            return {"parse": 1, "url": url, "header": dict(self.header)}
        if d.get("code") != 200 or not d.get("url"):
            return {"parse": 1, "url": url, "header": dict(self.header)}
        direct = self._play_decrypt(ts, str(d.get("url")))
        if not direct.startswith("http"):
            return {"parse": 1, "url": url, "header": dict(self.header)}
        return {"parse": 0, "url": direct, "header": {"User-Agent": self.header["User-Agent"], "Referer": self.site}}

    def localProxy(self, param):
        u = param.get("url", "") if isinstance(param, dict) else ""
        if not u:
            return [403, "text/plain", b"", None]
        h = dict(self.header)
        if self.s is not None:
            try:
                r = self.s.get(u, headers=h, timeout=15)
                return [200, r.headers.get("Content-Type", "application/octet-stream"), r.content, None]
            except Exception:
                pass
        try:
            import urllib.request
            req = urllib.request.Request(u, headers=h)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return [200, resp.headers.get("Content-Type", "application/octet-stream"), resp.read(), None]
        except Exception:
            return [403, "text/plain", b"", None]
