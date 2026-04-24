/**
 * API 客户端
 * 
 * 封装所有后端 API 调用
 */

class APIClient {
    constructor(baseURL = '/api') {
        this.baseURL = baseURL;
    }

    /**
     * 发送 HTTP 请求
     * @param {string} method - HTTP 方法
     * @param {string} endpoint - API 端点
     * @param {Object} data - 请求数据
     * @param {Object} params - 查询参数
     * @returns {Promise<Object>} 响应数据
     */
    async request(method, endpoint, data = null, params = null) {
        const url = new URL(`${this.baseURL}${endpoint}`, window.location.origin);

        // 添加查询参数
        if (params) {
            Object.keys(params).forEach(key => {
                if (params[key] !== null && params[key] !== undefined) {
                    url.searchParams.append(key, params[key]);
                }
            });
        }

        const options = {
            method,
            headers: {}
        };

        // 添加请求体（非 GET 请求）
        if (data && method !== 'GET') {
            if (data instanceof FormData) {
                options.body = data;
            } else {
                options.headers['Content-Type'] = 'application/json';
                options.body = JSON.stringify(data);
            }
        }

        try {
            const response = await fetch(url, options);
            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error?.message || result.detail || '请求失败');
            }

            return result;
        } catch (error) {
            console.error('API 请求失败:', error);
            throw error;
        }
    }

    // ==================== 相册 API ====================

    /**
     * 获取相册列表
     * @param {Object} params - 查询参数
     * @returns {Promise<Object>} 相册列表
     */
    async getAlbums(params = {}) {
        return this.request('GET', '/albums', null, params);
    }

    /**
     * 获取相册详情
     * @param {number} albumId - 相册 ID
     * @returns {Promise<Object>} 相册详情
     */
    async getAlbum(albumId) {
        return this.request('GET', `/albums/${albumId}`);
    }

    /**
     * 创建相册
     * @param {string} name - 相册名称
     * @returns {Promise<Object>} 创建的相册
     */
    async createAlbum(name) {
        return this.request('POST', '/albums', { name });
    }

    /**
     * 删除相册
     * @param {number} albumId - 相册 ID
     * @returns {Promise<Object>} 删除结果
     */
    async deleteAlbum(albumId) {
        return this.request('DELETE', `/albums/${albumId}`);
    }

    // ==================== 图片 API ====================

    /**
     * 获取图片列表
     * @param {Object} params - 查询参数
     * @returns {Promise<Object>} 图片列表
     */
    async getImages(params = {}) {
        return this.request('GET', '/images', null, params);
    }

    /**
     * 删除图片
     * @param {number} imageId - 图片 ID
     * @returns {Promise<Object>} 删除结果
     */
    async deleteImage(imageId) {
        return this.request('DELETE', `/images/${imageId}`);
    }

    // ==================== 上传 API ====================

    /**
     * 上传单张图片
     * @param {File} file - 图片文件
     * @param {string} albumName - 目标相册名称
     * @param {number} expiration - 过期时间（秒）
     * @returns {Promise<Object>} 上传结果
     */
    async uploadImage(file, albumName, expiration = null) {
        const formData = new FormData();
        formData.append('file', file);
        formData.append('album_name', albumName);
        if (expiration) {
            formData.append('expiration', expiration);
        }

        return this.request('POST', '/upload', formData);
    }

    /**
     * 批量上传图片
     * @param {File[]} files - 图片文件列表
     * @param {string} albumName - 目标相册名称
     * @returns {Promise<Object>} 批量上传结果
     */
    async uploadImages(files, albumName) {
        const formData = new FormData();
        files.forEach(file => {
            formData.append('files', file);
        });
        formData.append('album_name', albumName);

        return this.request('POST', '/upload/batch', formData);
    }

    // ==================== 统计 API ====================

    /**
     * 获取统计信息
     * @returns {Promise<Object>} 统计信息
     */
    async getStats() {
        return this.request('GET', '/stats');
    }

    // ==================== 健康检查 API ====================

    /**
     * 健康检查
     * @returns {Promise<Object>} 健康状态
     */
    async healthCheck() {
        return this.request('GET', '/health');
    }
}

// 创建全局 API 客户端实例
const apiClient = new APIClient();
