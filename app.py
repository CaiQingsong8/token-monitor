#!/usr/bin/env python3
"""
AI Token Dashboard - 本地代理服务
解决浏览器直接调用第三方 API 的 CORS 限制
运行: python app.py
访问: http://localhost:5678
"""

import json
import os
import requests
from datetime import datetime
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'config.json')


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {'deepseek_key': '', 'mimo_key': ''}


def save_config(cfg):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(cfg, f, indent=2)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/config', methods=['GET'])
def get_config():
    cfg = load_config()
    return jsonify({
        'has_deepseek': bool(cfg.get('deepseek_key')),
        'has_mimo': bool(cfg.get('mimo_key')),
        # 只返回脱敏前缀，不暴露完整 key
        'deepseek_key_hint': cfg['deepseek_key'][:8] + '...' if cfg.get('deepseek_key') else '',
        'mimo_key_hint': cfg['mimo_key'][:8] + '...' if cfg.get('mimo_key') else '',
    })


@app.route('/api/config', methods=['POST'])
def set_config():
    data = request.json
    cfg = load_config()
    if 'deepseek_key' in data and data['deepseek_key'].strip():
        cfg['deepseek_key'] = data['deepseek_key'].strip()
    if 'mimo_key' in data and data['mimo_key'].strip():
        cfg['mimo_key'] = data['mimo_key'].strip()
    save_config(cfg)
    return jsonify({'ok': True})


@app.route('/api/deepseek/balance')
def deepseek_balance():
    cfg = load_config()
    key = cfg.get('deepseek_key', '')
    if not key:
        return jsonify({'error': '未配置 DeepSeek API Key'}), 400
    try:
        resp = requests.get(
            'https://api.deepseek.com/user/balance',
            headers={'Authorization': f'Bearer {key}', 'Accept': 'application/json'},
            timeout=15
        )
        if resp.status_code == 401:
            return jsonify({'error': 'API Key 无效或已过期'}), 401
        resp.raise_for_status()
        data = resp.json()
        balance_infos = data.get('balance_infos', [])
        bi = balance_infos[0] if balance_infos else {}
        return jsonify({
            'platform': 'deepseek',
            'is_available': data.get('is_available', False),
            'currency': bi.get('currency', 'CNY'),
            'total_balance': float(bi.get('total_balance', 0)),
            'granted_balance': float(bi.get('granted_balance', 0)),
            'topped_up_balance': float(bi.get('topped_up_balance', 0)),
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        })
    except requests.exceptions.ConnectionError:
        return jsonify({'error': '网络连接失败，请检查网络'}), 502
    except requests.exceptions.Timeout:
        return jsonify({'error': '请求超时'}), 504
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/mimo/balance')
def mimo_balance():
    cfg = load_config()
    key = cfg.get('mimo_key', '')
    if not key:
        return jsonify({'error': '未配置 MiMo API Key'}), 400

    is_token_plan = key.startswith('tp-')

    try:
        if is_token_plan:
            # Token Plan Key: 走 token-plan-cn 或 token-plan-ams 端点
            # 官方未提供余额查询 API，用 /v1/models 验证 Key 有效性
            base = 'https://token-plan-cn.xiaomimimo.com/v1'
            resp = requests.get(
                f'{base}/models',
                headers={'Authorization': f'Bearer {key}', 'Accept': 'application/json'},
                timeout=15
            )
            if resp.status_code == 401:
                return jsonify({'error': 'Token Plan Key 无效或已过期，请在控制台重新生成'}), 401
            if resp.status_code == 200:
                # Key 有效，但无余额 API，返回 token_plan 标记让前端展示跳转卡片
                return jsonify({
                    'platform': 'mimo',
                    'key_type': 'token_plan',
                    'key_valid': True,
                    'console_url': 'https://platform.xiaomimimo.com/console/plan-manage',
                    'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                })
            # 其他状态码也尝试 ams 节点
            resp2 = requests.get(
                'https://token-plan-ams.xiaomimimo.com/v1/models',
                headers={'Authorization': f'Bearer {key}', 'Accept': 'application/json'},
                timeout=15
            )
            if resp2.status_code == 200:
                return jsonify({
                    'platform': 'mimo',
                    'key_type': 'token_plan',
                    'key_valid': True,
                    'console_url': 'https://platform.xiaomimimo.com/console/plan-manage',
                    'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                })
            return jsonify({'error': f'Key 验证失败 (cn:{resp.status_code} ams:{resp2.status_code})'}), 502
        else:
            # 普通 sk- Key: 走 platform 账户接口
            resp = requests.get(
                'https://platform.xiaomimimo.com/api/v1/user/balance',
                headers={'Authorization': f'Bearer {key}', 'Accept': 'application/json'},
                timeout=15
            )
            if resp.status_code == 401:
                return jsonify({'error': 'API Key 无效或已过期'}), 401
            resp.raise_for_status()
            return _parse_mimo_response(resp.json())

    except requests.exceptions.ConnectionError:
        return jsonify({'error': '网络连接失败'}), 502
    except requests.exceptions.Timeout:
        return jsonify({'error': '请求超时'}), 504
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def _parse_mimo_response(data):
    if 'data' in data:
        info = data['data'] if isinstance(data['data'], dict) else (data['data'][0] if data['data'] else {})
    else:
        info = data
    return jsonify({
        'platform': 'mimo',
        'key_type': 'account',
        'total_balance': float(info.get('total_balance', info.get('balance', 0))),
        'used_tokens': info.get('used_tokens', info.get('usage', None)),
        'remaining_tokens': info.get('remaining_tokens', None),
        'plan': info.get('plan', info.get('package', '')),
        'expire_at': info.get('expire_at', info.get('expired_at', '')),
        'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    })


if __name__ == '__main__':
    print("=" * 50)
    print("  AI Token Dashboard 启动中...")
    print("  访问: http://localhost:5678")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5678, debug=False)
