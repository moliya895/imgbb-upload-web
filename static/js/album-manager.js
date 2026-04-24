/**
 * 相册管理模块
 * 
 * 负责相册列表的加载、渲染、搜索、创建和删除
 */

class AlbumManager {
    constructor(apiClient) {
        this.apiClient = apiClient;
        this.currentAlbumId = null;
        this.albums = [];
        this.searchQuery = '';
    }

    /**
     * 初始化相册管理器
     */
    async init() {
        this.bindEvents();
        await this.loadAlbums();
    }

    /**
     * 绑定事件监听器
     */
    bindEvents() {
        // 搜索框
        const searchInput = document.getElementById('album-search');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                this.searchQuery = e.target.value;
                this.filterAlbums();
            });
        }

        // 创建相册按钮
        const createBtn = document.getElementById('create-album-btn');
        if (createBtn) {
            createBtn.addEventListener('click', () => this.showCreateDialog());
        }

        // 刷新按钮
        const refreshBtn = document.getElementById('refresh-albums-btn');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => this.loadAlbums());
        }
    }

    /**
     * 加载相册列表
     */
    async loadAlbums() {
        try {
            const response = await this.apiClient.getAlbums();
            this.albums = response.data || [];
            this.renderAlbums();
        } catch (error) {
            console.error('加载相册失败:', error);
            this.showError('加载相册失败: ' + error.message);
        }
    }

    /**
     * 渲染相册列表
     */
    renderAlbums() {
        const container = document.getElementById('album-list');
        if (!container) return;

        if (this.albums.length === 0) {
            container.innerHTML = '<div class="empty-state">暂无相册</div>';
            return;
        }

        container.innerHTML = this.albums.map(album => `
            <div class="album-item ${album.id === this.currentAlbumId ? 'active' : ''}" 
                 data-album-id="${album.id}">
                <div class="album-info" onclick="albumManager.selectAlbum(${album.id})">
                    <div class="album-name">${this.escapeHtml(album.name)}</div>
                    <div class="album-count">${album.image_count} 张图片</div>
                </div>
                <div class="album-actions">
                    <button class="btn-icon" onclick="albumManager.deleteAlbum(${album.id}, '${this.escapeHtml(album.name)}')" 
                            title="删除相册">
                        <i class="icon-delete">🗑️</i>
                    </button>
                </div>
            </div>
        `).join('');
    }

    /**
     * 过滤相册（搜索）
     */
    filterAlbums() {
        const container = document.getElementById('album-list');
        if (!container) return;

        const items = container.querySelectorAll('.album-item');
        items.forEach(item => {
            const name = item.querySelector('.album-name').textContent.toLowerCase();
            const matches = name.includes(this.searchQuery.toLowerCase());
            item.style.display = matches ? 'flex' : 'none';
        });
    }

    /**
     * 选择相册
     * @param {number} albumId - 相册 ID
     */
    async selectAlbum(albumId) {
        this.currentAlbumId = albumId;
        this.renderAlbums();

        // 触发自定义事件，通知图片管理器加载图片
        const event = new CustomEvent('albumSelected', { detail: { albumId } });
        document.dispatchEvent(event);
    }

    /**
     * 显示创建相册对话框
     */
    showCreateDialog() {
        const name = prompt('请输入相册名称:');
        if (name && name.trim()) {
            this.createAlbum(name.trim());
        }
    }

    /**
     * 创建相册
     * @param {string} name - 相册名称
     */
    async createAlbum(name) {
        try {
            await this.apiClient.createAlbum(name);
            this.showSuccess('相册创建成功');
            await this.loadAlbums();
        } catch (error) {
            console.error('创建相册失败:', error);
            this.showError('创建相册失败: ' + error.message);
        }
    }

    /**
     * 删除相册
     * @param {number} albumId - 相册 ID
     * @param {string} albumName - 相册名称
     */
    async deleteAlbum(albumId, albumName) {
        if (!confirm(`确定要删除相册"${albumName}"吗？\n\n注意：这将删除相册中的所有图片记录（不会删除 ImgBB 上的图片）。`)) {
            return;
        }

        try {
            await this.apiClient.deleteAlbum(albumId);
            this.showSuccess('相册删除成功');

            // 如果删除的是当前选中的相册，清除选中状态
            if (this.currentAlbumId === albumId) {
                this.currentAlbumId = null;
                // 触发事件，清空图片列表
                const event = new CustomEvent('albumSelected', { detail: { albumId: null } });
                document.dispatchEvent(event);
            }

            await this.loadAlbums();
        } catch (error) {
            console.error('删除相册失败:', error);
            this.showError('删除相册失败: ' + error.message);
        }
    }

    /**
     * 获取当前选中的相册 ID
     * @returns {number|null} 相册 ID
     */
    getCurrentAlbumId() {
        return this.currentAlbumId;
    }

    /**
     * 转义 HTML 特殊字符
     * @param {string} text - 文本
     * @returns {string} 转义后的文本
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * 显示成功消息
     * @param {string} message - 消息内容
     */
    showSuccess(message) {
        // 简单的提示实现，可以替换为更好的 UI 组件
        alert(message);
    }

    /**
     * 显示错误消息
     * @param {string} message - 消息内容
     */
    showError(message) {
        alert('错误: ' + message);
    }
}

// 创建全局相册管理器实例
let albumManager;
