// ==UserScript==
// @name         Token Monitor Cookie同步
// @namespace    http://tampermonkey.net/
// @version      1.0
// @description  自动同步mimo平台Cookie到Token Monitor后端
// @author       You
// @match        https://platform.xiaomimimo.com/*
// @grant        GM_xmlhttpRequest
// @grant        GM_setValue
// @grant        GM_getValue
// @connect      localhost
// @connect      127.0.0.1
// @run-at       document-idle
// ==/UserScript==

(function() {
    'use strict';

    // 配置 - 修改这里的地址为你部署的后端地址
    const CONFIG = {
        backendUrl: 'http://localhost:5001', // Token Monitor后端地址
        syncInterval: 5 * 60 * 1000, // 同步间隔：5分钟
        checkInterval: 60 * 1000, // 检查间隔：1分钟
    };

    // 状态显示
    let statusDiv = null;

    // 初始化
    function init() {
        createStatusDiv();
        // 页面加载后立即同步一次
        setTimeout(syncCookie, 2000);
        // 定期检查并同步
        setInterval(checkAndSync, CONFIG.checkInterval);
    }

    // 创建状态显示div
    function createStatusDiv() {
        statusDiv = document.createElement('div');
        statusDiv.id = 'token-monitor-sync-status';
        statusDiv.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 12px 16px;
            border-radius: 8px;
            font-size: 13px;
            z-index: 99999;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
            transition: opacity 0.3s;
            cursor: pointer;
            max-width: 300px;
        `;
        statusDiv.innerHTML = ' Token Monitor同步中...';
        statusDiv.onclick = () => {
            syncCookie();
        };
        document.body.appendChild(statusDiv);

        // 5秒后半透明
        setTimeout(() => {
            if (statusDiv) statusDiv.style.opacity = '0.7';
        }, 5000);
    }

    // 更新状态显示
    function updateStatus(message, type = 'info') {
        if (!statusDiv) return;
        const icons = {
            'info': '',
            'success': '',
            'error': '',
            'warning': ''
        };
        statusDiv.innerHTML = `${icons[type] || ''} ${message}`;
        statusDiv.style.opacity = '1';

        // 3秒后半透明
        setTimeout(() => {
            if (statusDiv) statusDiv.style.opacity = '0.7';
        }, 3000);
    }

    // 获取当前页面的Cookie
    function getCookie() {
        return document.cookie;
    }

    // 同步Cookie到后端
    function syncCookie() {
        const cookie = getCookie();
        if (!cookie) {
            updateStatus('未获取到Cookie', 'warning');
            return;
        }

        updateStatus('正在同步Cookie...', 'info');

        GM_xmlhttpRequest({
            method: 'POST',
            url: `${CONFIG.backendUrl}/api/cookie/auto-update`,
            headers: {
                'Content-Type': 'application/json',
            },
            data: JSON.stringify({
                platform: 'mimo',
                cookie: cookie
            }),
            onload: function(response) {
                try {
                    const data = JSON.parse(response.responseText);
                    if (data.success) {
                        updateStatus('Cookie同步成功', 'success');
                        GM_setValue('lastSync', Date.now());
                        GM_setValue('syncStatus', 'success');
                    } else {
                        updateStatus(`同步失败: ${data.error}`, 'error');
                        GM_setValue('syncStatus', 'error');
                    }
                } catch (e) {
                    updateStatus('解析响应失败', 'error');
                    GM_setValue('syncStatus', 'error');
                }
            },
            onerror: function(error) {
                updateStatus('网络请求失败', 'error');
                GM_setValue('syncStatus', 'error');
                console.error('Token Monitor同步失败:', error);
            }
        });
    }

    // 检查是否需要同步
    function checkAndSync() {
        const lastSync = GM_getValue('lastSync', 0);
        const now = Date.now();

        // 如果距离上次同步超过同步间隔，则同步
        if (now - lastSync >= CONFIG.syncInterval) {
            syncCookie();
        }
    }

    // 启动
    if (document.readyState === 'complete') {
        init();
    } else {
        window.addEventListener('load', init);
    }
})();
