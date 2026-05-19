import requests
import json
import os
from datetime import datetime


class MimoScraper:
    """mimo平台：API Key 验证 + Cookie 爬取用量"""

    def __init__(self, config_file=None):
        if config_file is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.config_file = os.path.join(base_dir, 'config', 'mimo.json')
        else:
            self.config_file = config_file
        self.cookie_file = os.path.join(os.path.dirname(self.config_file), '..', 'cookies', 'mimo.json')
        self.session = requests.Session()
        self.session.headers.update({
            'accept': 'application/json',
            'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        })
        self.api_key = ''
        self._load_config()
        self._load_cookies()

    def _load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.api_key = config.get('api_key', '')
                print(f"✅ 已加载mimo配置")
            except Exception as e:
                print(f"⚠️ 加载配置失败: {e}")

    def set_api_key(self, api_key):
        self.api_key = api_key
        os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
        with open(self.config_file, 'w') as f:
            json.dump({'api_key': self.api_key}, f, indent=2)
        print(f"✅ 已保存mimo API Key")

    def _load_cookies(self):
        if os.path.exists(self.cookie_file):
            try:
                with open(self.cookie_file, 'r') as f:
                    cookies = json.load(f)
                    for c in cookies:
                        self.session.cookies.set(c['name'], c['value'], domain=c.get('domain', ''))
                print(f"✅ 已加载mimo Cookie")
            except Exception as e:
                print(f"⚠️ 加载Cookie失败: {e}")

    def set_cookies(self, cookie_string):
        """设置浏览器 Cookie"""
        cookies = []
        for item in cookie_string.split(';'):
            item = item.strip()
            if '=' in item:
                name, value = item.split('=', 1)
                name, value = name.strip(), value.strip()
                if (value.startswith('"') and value.endswith('"')) or \
                   (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]
                value = value.encode('ascii', 'ignore').decode('ascii')
                cookies.append({'name': name, 'value': value})
        os.makedirs(os.path.dirname(self.cookie_file), exist_ok=True)
        with open(self.cookie_file, 'w') as f:
            json.dump(cookies, f, indent=2)
        for c in cookies:
            self.session.cookies.set(c['name'], c['value'])
        print(f"✅ 已保存mimo Cookie")
        return True

    def get_token_usage(self):
        """获取用量数据：优先用 Cookie 爬取真实用量，无 Cookie 则验证 API Key"""
        has_cookie = bool(self.session.cookies)

        # 有 Cookie 尝试爬用量
        if has_cookie:
            result = self._fetch_usage_via_cookie()
            if result['success']:
                return result

        # 无 Cookie 或 Cookie 失效，走 API Key 验证
        if not self.api_key:
            return {'success': False, 'error': '未配置 API Key 或 Cookie', 'data': None}

        is_token_plan = self.api_key.startswith('tp-')
        if is_token_plan:
            return self._query_token_plan()
        else:
            return self._query_sk_key()

    def _fetch_usage_via_cookie(self):
        """用 Cookie 调 /api/v1/tokenPlan/usage 获取真实用量"""
        try:
            api_url = 'https://platform.xiaomimimo.com/api/v1/tokenPlan/usage'
            headers = {
                'accept': '*/*',
                'accept-language': 'zh',
                'content-type': 'application/json',
                'referer': 'https://platform.xiaomimimo.com/console/plan-manage',
                'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
                'x-timezone': 'Asia/Shanghai',
            }
            resp = self.session.get(api_url, headers=headers, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                return self._parse_usage(data)
            elif resp.status_code in [401, 403]:
                return {'success': False, 'error': 'Cookie已过期', 'data': None}
            else:
                return {'success': False, 'error': f'HTTP {resp.status_code}', 'data': None}
        except Exception as e:
            return {'success': False, 'error': str(e), 'data': None}

    def _parse_usage(self, data):
        try:
            month_usage = data.get('data', {}).get('monthUsage', {})
            items = month_usage.get('items', [])
            result = {
                'platform': 'mimo',
                'source': 'cookie',
                'total_tokens': 0,
                'used_tokens': 0,
                'remaining_tokens': 0,
                'usage_rate': 0,
                'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            }
            if items:
                item = items[0]
                result['total_tokens'] = item.get('limit', 0)
                result['used_tokens'] = item.get('used', 0)
                result['remaining_tokens'] = result['total_tokens'] - result['used_tokens']
                result['usage_rate'] = round(item.get('percent', 0) * 100, 2)
            return {'success': True, 'error': None, 'data': result}
        except Exception as e:
            return {'success': False, 'error': f'数据解析错误: {e}', 'data': None}

    def _query_token_plan(self):
        """tp- Key: 验证有效性"""
        endpoints = [
            'https://token-plan-cn.xiaomimimo.com/v1/models',
            'https://token-plan-ams.xiaomimimo.com/v1/models',
        ]
        headers = {'Authorization': f'Bearer {self.api_key}', 'Accept': 'application/json'}
        for url in endpoints:
            try:
                resp = self.session.get(url, headers=headers, timeout=15)
                if resp.status_code == 200:
                    return {
                        'success': True, 'error': None,
                        'data': {
                            'platform': 'mimo', 'key_type': 'token_plan', 'key_valid': True,
                            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        }
                    }
                elif resp.status_code == 401:
                    return {'success': False, 'error': 'Token Plan Key 无效或已过期', 'data': None}
            except Exception:
                continue
        return {'success': False, 'error': 'Key 验证失败', 'data': None}

    def _query_sk_key(self):
        """sk- Key: 验证有效性并获取模型列表"""
        headers = {'Authorization': f'Bearer {self.api_key}', 'Accept': 'application/json'}
        try:
            resp = self.session.get('https://api.xiaomimimo.com/v1/models', headers=headers, timeout=15)
            if resp.status_code == 401:
                return {'success': False, 'error': 'API Key 无效或已过期', 'data': None}
            resp.raise_for_status()
            data = resp.json()
            models = [m['id'] for m in data.get('data', [])]
            return {
                'success': True, 'error': None,
                'data': {
                    'platform': 'mimo', 'key_type': 'account', 'key_valid': True,
                    'models': models,
                    'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                }
            }
        except Exception as e:
            return {'success': False, 'error': str(e), 'data': None}

    # --- 兼容接口 ---

    def check_login_status(self):
        if not self.api_key and not self.session.cookies:
            return {'logged_in': False, 'message': '未配置'}
        r = self.get_token_usage()
        return {'logged_in': r['success'], 'message': r.get('error') or '正常'}

    def check_cookie_valid(self):
        return self.check_login_status()
