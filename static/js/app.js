/**
 * 应用初始化脚本
 * 
 * 初始化所有管理器并加载数据
 */

// 全局变量
let currentImages = [];
let currentImageIndex = 0;

/**
 * 应用初始化
 */
async function initApp() {
    console.log('初始化应用...');

    // 创建管理器实例
    window.albumManager = new AlbumManager(apiClient);
    window.imageManager = new ImageManager(apiClient);
    window.uploadManager = new UploadManager(apiClient);

    // 初始化管理器
    await albumManager.init();
    await imageManager.init();
    uploadManager.init();

    // 加载统计信息
    await loadStats();

    // 监听图片预览事件
    document.addEventListener('imagePreview', (e) => {
        currentImages = e.detail.images;
        currentImageIndex = e.detail.currentIndex;
        openModal();
    });

    console.log('应用初始化完成');
}

/**
 * 加载统计信息
 */
async function loadStats() {
    try {
        const response = await apiClient.getStats();
        const stats = response.data;

        // 更新统计信息显示
        document.getElementById('stats-albums').textContent = `${stats.total_albums} 个相册`;
        document.getElementById('stats-images').textContent = `${stats.total_images} 张图片`;
        document.getElementById('stats-size').textContent = formatFileSize(stats.total_size);
    } catch (error) {
        console.error('加载统计信息失败:', error);
    }
}

/**
 * 格式化文件大小
 * @param {number} bytes - 字节数
 * @returns {string} 格式化后的大小
 */
function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    return (bytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
}

/**
 * 打开图片预览模态框
 */
function openModal() {
    if (currentImages.length === 0) return;

    const modal = document.getElementById('image-modal');
    const modalImage = document.getElementById('modal-image');

    if (modal && modalImage) {
        const image = currentImages[currentImageIndex];
        modalImage.src = image.url;
        modalImage.alt = image.file_name;
        modal.style.display = 'flex';

        // 添加键盘导航
        document.addEventListener('keydown', handleKeyPress);
    }
}

/**
 * 关闭图片预览模态框
 */
function closeModal() {
    const modal = document.getElementById('image-modal');
    if (modal) {
        modal.style.display = 'none';
        document.removeEventListener('keydown', handleKeyPress);
    }
}

/**
 * 上一张图片
 */
function prevImage() {
    if (currentImageIndex > 0) {
        currentImageIndex--;
        updateModalImage();
    }
}

/**
 * 下一张图片
 */
function nextImage() {
    if (currentImageIndex < currentImages.length - 1) {
        currentImageIndex++;
        updateModalImage();
    }
}

/**
 * 更新模态框图片
 */
function updateModalImage() {
    const modalImage = document.getElementById('modal-image');
    if (modalImage && currentImages[currentImageIndex]) {
        const image = currentImages[currentImageIndex];
        modalImage.src = image.url;
        modalImage.alt = image.file_name;
    }
}

/**
 * 处理键盘按键
 * @param {KeyboardEvent} e - 键盘事件
 */
function handleKeyPress(e) {
    switch (e.key) {
        case 'Escape':
            closeModal();
            break;
        case 'ArrowLeft':
            prevImage();
            break;
        case 'ArrowRight':
            nextImage();
            break;
    }
}

// 点击模态框背景关闭
document.addEventListener('click', (e) => {
    const modal = document.getElementById('image-modal');
    if (e.target === modal) {
        closeModal();
    }
});

// 页面加载完成后初始化应用
document.addEventListener('DOMContentLoaded', initApp);
