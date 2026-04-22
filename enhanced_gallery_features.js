// ========== 增强版相册功能 ==========
// 包含：侧边栏、批量操作、EXIF 查看、重命名等

// ========== 懒加载功能 ==========
function setupLazyLoading() {
    const lazyImages = document.querySelectorAll('.lazy-image');
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.add('loaded');
                observer.unobserve(img);
            }
        });
    }, {
        rootMargin: '50px'
    });
    
    lazyImages.forEach(img => imageObserver.observe(img));
}

// 全局状态
const state = {
    currentAlbum: null,  // null 表示显示所有相册
    batchMode: false,
    selectedImages: new Set(),
    currentImageIndex: -1,
    visibleImages: []
};

// ========== 侧边栏功能 ==========
function initSidebar() {
    const sidebar = document.getElementById('sidebar');
    const toggleBtn = document.getElementById('toggleSidebar');
    const albumItems = document.querySelectorAll('.album-item');
    
    if (!sidebar || !toggleBtn) {
        console.error('❌ 侧边栏元素未找到');
        return;
    }
    
    // 切换侧边栏
    toggleBtn.addEventListener('click', () => {
        sidebar.classList.toggle('collapsed');
        toggleBtn.textContent = sidebar.classList.contains('collapsed') ? '▶' : '◀';
    });
    
    // 相册点击
    albumItems.forEach(item => {
        item.addEventListener('click', () => {
            const albumName = item.dataset.album;
            selectAlbum(albumName);
        });
    });
}

function selectAlbum(albumName) {
    state.currentAlbum = albumName;
    
    // 更新选中状态
    document.querySelectorAll('.album-item').forEach(item => {
        item.classList.toggle('selected', item.dataset.album === albumName);
    });
    
    // 过滤图片
    filterImages();
}

// ========== 批量操作功能 ==========
function initBatchMode() {
    const batchModeBtn = document.getElementById('batchModeBtn');
    const selectAllBtn = document.getElementById('selectAllBtn');
    const deselectAllBtn = document.getElementById('deselectAllBtn');
    const batchDeleteBtn = document.getElementById('batchDeleteBtn');
    const batchActions = document.getElementById('batchActions');
    
    if (!batchModeBtn || !batchActions) {
        console.error('❌ 批量操作元素未找到');
        return;
    }
    
    // 切换批量模式
    batchModeBtn.addEventListener('click', () => {
        state.batchMode = !state.batchMode;
        document.body.classList.toggle('batch-mode', state.batchMode);
        batchActions.style.display = state.batchMode ? 'flex' : 'none';
        
        if (!state.batchMode) {
            state.selectedImages.clear();
            updateSelectedCount();
            updateImageSelection();
        }
    });
    
    if (!selectAllBtn || !deselectAllBtn || !batchDeleteBtn) {
        console.warn('⚠️ 部分批量操作按钮未找到');
        return;
    }
    
    // 全选
    selectAllBtn.addEventListener('click', () => {
        state.visibleImages.forEach(img => {
            state.selectedImages.add(img.url);
        });
        updateSelectedCount();
        updateImageSelection();
    });
    
    // 取消全选
    deselectAllBtn.addEventListener('click', () => {
        state.selectedImages.clear();
        updateSelectedCount();
        updateImageSelection();
    });
    
    // 批量删除
    batchDeleteBtn.addEventListener('click', () => {
        if (state.selectedImages.size === 0) {
            alert('请先选择要删除的图片');
            return;
        }
        
        if (confirm(`确定要删除 ${state.selectedImages.size} 张图片吗？此操作不可恢复！`)) {
            batchDeleteImages();
        }
    });
    
    // 图片复选框
    document.addEventListener('change', (e) => {
        if (e.target.classList.contains('image-checkbox')) {
            const card = e.target.closest('.image-card');
            const imageUrl = card.dataset.url;
            
            if (e.target.checked) {
                state.selectedImages.add(imageUrl);
            } else {
                state.selectedImages.delete(imageUrl);
            }
            
            updateSelectedCount();
            updateImageSelection();
        }
    });
}

function updateSelectedCount() {
    const countEl = document.getElementById('selectedCount');
    if (countEl) {
        countEl.textContent = `已选择: ${state.selectedImages.size}`;
    }
}

function updateImageSelection() {
    document.querySelectorAll('.image-card').forEach(card => {
        const imageUrl = card.dataset.url;
        const checkbox = card.querySelector('.image-checkbox');
        const isSelected = state.selectedImages.has(imageUrl);
        
        card.classList.toggle('selected', isSelected);
        if (checkbox) {
            checkbox.checked = isSelected;
        }
    });
}

function batchDeleteImages() {
    const deleteUrls = Array.from(state.selectedImages);
    
    // 打开删除链接（ImgBB 的删除页面）
    deleteUrls.forEach((url, index) => {
        const imageData = findImageByUrl(url);
        if (imageData && imageData.delete_url) {
            setTimeout(() => {
                window.open(imageData.delete_url, '_blank');
            }, index * 500); // 延迟打开，避免浏览器阻止
        }
    });
    
    alert(`已打开 ${deleteUrls.length} 个删除页面，请在新标签页中确认删除`);
}

// ========== EXIF 查看功能 ==========
function initExifViewer() {
    const viewExifBtn = document.getElementById('viewExifBtn');
    const exifPanel = document.getElementById('exifPanel');
    
    if (!viewExifBtn || !exifPanel) {
        console.warn('⚠️ EXIF 查看元素未找到');
        return;
    }
    
    viewExifBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        const isVisible = exifPanel.style.display !== 'none';
        exifPanel.style.display = isVisible ? 'none' : 'block';
        
        if (!isVisible) {
            loadExifData();
        }
    });
}

function loadExifData() {
    const currentImage = state.visibleImages[state.currentImageIndex];
    if (!currentImage) return;
    
    const exifContent = document.getElementById('exifContent');
    
    // 显示基本信息
    exifContent.innerHTML = `
        <div><strong>文件名:</strong> ${currentImage.file_name}</div>
        <div><strong>大小:</strong> ${formatFileSize(currentImage.size)}</div>
        <div><strong>上传时间:</strong> ${currentImage.uploaded_at}</div>
        <div><strong>URL:</strong> <a href="${currentImage.url}" target="_blank" style="color: #667eea;">查看原图</a></div>
    `;
    
    // 注意：ImgBB 上传后的图片可能已经去除了 EXIF 信息
    // 这里只显示我们数据库中存储的信息
}

// ========== 图片导航功能 ==========
function initImageNavigation() {
    const prevBtn = document.getElementById('prevImageBtn');
    const nextBtn = document.getElementById('nextImageBtn');
    const downloadBtn = document.getElementById('downloadImageBtn');
    const deleteBtn = document.getElementById('deleteImageBtn');
    
    if (!prevBtn || !nextBtn) {
        console.warn('⚠️ 图片导航按钮未找到');
        return;
    }
    
    prevBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        navigateImage(-1);
    });
    
    nextBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        navigateImage(1);
    });
    
    if (downloadBtn) {
        downloadBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            downloadCurrentImage();
        });
    }
    
    if (deleteBtn) {
        deleteBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            deleteCurrentImage();
        });
    }
    
    // 键盘导航
    document.addEventListener('keydown', (e) => {
        const lightbox = document.getElementById('lightbox');
        if (!lightbox || lightbox.style.display !== 'block') return;
        
        if (e.key === 'ArrowLeft') {
            navigateImage(-1);
        } else if (e.key === 'ArrowRight') {
            navigateImage(1);
        } else if (e.key === 'Escape') {
            closeLightbox();
        }
    });
}

function navigateImage(direction) {
    const newIndex = state.currentImageIndex + direction;
    
    if (newIndex >= 0 && newIndex < state.visibleImages.length) {
        state.currentImageIndex = newIndex;
        const image = state.visibleImages[newIndex];
        openLightbox(image.url, image.file_name);
    }
}

function downloadCurrentImage() {
    const currentImage = state.visibleImages[state.currentImageIndex];
    if (!currentImage) return;
    
    // 由于跨域限制，直接打开图片 URL 让用户右键保存
    // 或者在新标签页打开，用户可以右键另存为
    window.open(currentImage.url, '_blank');
    
    // 提示用户如何保存
    setTimeout(() => {
        alert('图片已在新标签页打开，请右键点击图片选择"图片另存为"来下载');
    }, 500);
}

function deleteCurrentImage() {
    const currentImage = state.visibleImages[state.currentImageIndex];
    if (!currentImage) return;
    
    if (confirm(`确定要删除图片 "${currentImage.file_name}" 吗？`)) {
        window.open(currentImage.delete_url, '_blank');
        alert('请在新打开的页面中确认删除');
    }
}

// ========== 搜索和过滤 ==========
function initSearch() {
    const searchInput = document.getElementById('searchInput');
    
    if (!searchInput) {
        console.error('❌ 搜索输入框未找到');
        return;
    }
    
    searchInput.addEventListener('input', () => {
        filterImages();
    });
}

function filterImages() {
    const searchInput = document.getElementById('searchInput');
    const imageCards = document.querySelectorAll('.image-card');
    const noResults = document.getElementById('noResults');
    
    if (!searchInput) {
        console.error('❌ filterImages: 搜索输入框未找到');
        return;
    }
    
    const searchTerm = searchInput.value.toLowerCase();
    
    let visibleCount = 0;
    state.visibleImages = [];
    
    console.log(`🔍 过滤图片: 搜索词="${searchTerm}", 当前相册="${state.currentAlbum || '全部'}"`);
    
    imageCards.forEach(card => {
        const filename = card.dataset.filename.toLowerCase();
        const album = card.dataset.album;
        
        const matchesSearch = filename.includes(searchTerm);
        const matchesAlbum = !state.currentAlbum || album === state.currentAlbum;
        
        if (matchesSearch && matchesAlbum) {
            card.style.display = 'block';
            visibleCount++;
            
            // 添加到可见列表
            const imageUrl = card.dataset.url;
            const imageData = findImageByUrl(imageUrl);
            if (imageData) {
                state.visibleImages.push(imageData);
            }
        } else {
            card.style.display = 'none';
        }
    });
    
    console.log(`✅ 显示 ${visibleCount} 张图片`);
    
    if (noResults) {
        noResults.style.display = visibleCount === 0 ? 'block' : 'none';
    }
}

// ========== 工具函数 ==========
function findImageByUrl(url) {
    for (const album of ALBUMS_DATA) {
        const image = album.images.find(img => img.url === url);
        if (image) {
            return image;
        }
    }
    return null;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// ========== 删除相册功能 ==========
function deleteAlbum(albumName) {
    // 找到该相册的所有图片
    const album = ALBUMS_DATA.find(a => a.name === albumName);
    if (!album) {
        alert('相册不存在');
        return;
    }
    
    const imageCount = album.images.length;
    
    if (!confirm(`确定要删除相册 "${albumName}" 吗？\n\n该相册包含 ${imageCount} 张图片。\n\n操作说明：\n1. 点击确定后，将打开所有图片的 ImgBB 删除页面\n2. 在每个页面中确认删除图片\n3. 然后在命令行执行命令删除数据库记录\n4. 最后刷新页面`)) {
        return;
    }
    
    // 打开所有图片的删除链接
    let openedCount = 0;
    album.images.forEach((image, index) => {
        if (image.delete_url) {
            setTimeout(() => {
                window.open(image.delete_url, '_blank');
                openedCount++;
            }, index * 500); // 每隔 0.5 秒打开一个，避免浏览器阻止
        }
    });
    
    // 显示后续操作说明
    setTimeout(() => {
        const dialog = document.createElement('div');
        dialog.style.cssText = `
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            z-index: 10001;
            max-width: 600px;
        `;
        
        dialog.innerHTML = `
            <h3 style="margin-bottom: 15px; color: #333;">删除相册 - 后续步骤</h3>
            <div style="margin-bottom: 20px;">
                <p style="margin-bottom: 10px; line-height: 1.6;">✅ 已打开 ${openedCount} 个 ImgBB 删除页面</p>
                <p style="margin-bottom: 15px; line-height: 1.6; color: #666;">请在每个标签页中确认删除图片。</p>
            </div>
            
            <div style="background: #fff3cd; padding: 15px; border-radius: 8px; margin-bottom: 20px; border-left: 4px solid #ffc107;">
                <p style="margin-bottom: 10px; font-weight: 600; color: #856404;">⚠️ 删除图片后，执行以下命令删除数据库记录：</p>
                <div style="background: #f5f5f5; padding: 12px; border-radius: 6px; font-family: monospace; margin-top: 10px; color: #333;">
                    python cli.py delete-album "${albumName}"
                </div>
            </div>
            
            <p style="margin-bottom: 20px; color: #666; font-size: 14px;">执行命令后刷新页面即可看到更新。</p>
            
            <div style="display: flex; gap: 10px;">
                <button onclick="copyDeleteCommand('${albumName}')" 
                        style="flex: 1; background: #667eea; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer;">
                    📋 复制命令
                </button>
                <button onclick="this.parentElement.parentElement.remove(); document.getElementById('deleteAlbumOverlay').remove();" 
                        style="flex: 1; background: #6c757d; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer;">
                    关闭
                </button>
            </div>
        `;
        
        // 添加遮罩层
        const overlay = document.createElement('div');
        overlay.id = 'deleteAlbumOverlay';
        overlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: rgba(0,0,0,0.5);
            z-index: 10000;
        `;
        
        document.body.appendChild(overlay);
        document.body.appendChild(dialog);
    }, 1000);
}

function copyDeleteCommand(albumName) {
    const command = `python cli.py delete-album "${albumName}"`;
    
    // 创建临时文本框
    const textarea = document.createElement('textarea');
    textarea.value = command;
    textarea.style.position = 'fixed';
    textarea.style.opacity = '0';
    document.body.appendChild(textarea);
    textarea.select();
    
    try {
        document.execCommand('copy');
        alert('✅ 命令已复制到剪贴板！');
    } catch (err) {
        alert('❌ 复制失败，请手动复制命令');
    }
    
    document.body.removeChild(textarea);
}

function openLightbox(imageUrl, imageName) {
    const lightbox = document.getElementById('lightbox');
    const lightboxImage = document.getElementById('lightboxImage');
    const lightboxCaption = document.getElementById('lightboxCaption');
    const exifPanel = document.getElementById('exifPanel');
    
    // 找到当前图片的索引
    state.currentImageIndex = state.visibleImages.findIndex(img => img.url === imageUrl);
    
    lightboxImage.src = imageUrl;
    lightboxCaption.textContent = imageName;
    lightbox.style.display = 'block';
    exifPanel.style.display = 'none';
    
    document.body.style.overflow = 'hidden';
}

function closeLightbox() {
    const lightbox = document.getElementById('lightbox');
    const exifPanel = document.getElementById('exifPanel');
    
    lightbox.style.display = 'none';
    exifPanel.style.display = 'none';
    document.body.style.overflow = 'auto';
}

// ========== 初始化 ==========
function initEnhancedGallery() {
    setupLazyLoading();
    initSidebar();
    initBatchMode();
    initExifViewer();
    initImageNavigation();
    initSearch();
    
    // 初始化可见图片列表
    filterImages();
    
    console.log('✅ 增强版相册功能已加载');
}

// 页面加载完成后初始化
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initEnhancedGallery);
} else {
    initEnhancedGallery();
}
