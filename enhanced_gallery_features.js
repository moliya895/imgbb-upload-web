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
    
    // 提示：仅删除数据库记录，不删除云端图片
    alert(`⚠️ 注意：\n\n本系统只管理数据库记录，不会删除 ImgBB 云端的图片。\n\n如需删除云端图片，请：\n1. 手动访问 ImgBB 网站\n2. 登录您的账号\n3. 在相册中删除图片\n\n已选择 ${deleteUrls.length} 张图片。`);
    
    // 清空选择
    state.selectedImages.clear();
    updateSelectedCount();
    updateImageSelection();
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
    const lightboxImage = document.getElementById('lightboxImage');
    
    // 获取图片分辨率
    let resolution = '加载中...';
    if (lightboxImage && lightboxImage.naturalWidth && lightboxImage.naturalHeight) {
        resolution = `${lightboxImage.naturalWidth} × ${lightboxImage.naturalHeight}`;
    }
    
    // 显示基本信息
    exifContent.innerHTML = `
        <div><strong>文件名:</strong> ${currentImage.file_name}</div>
        <div><strong>分辨率:</strong> ${resolution}</div>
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
    
    // 鼠标滚轮导航 + Ctrl+滚轮缩放
    const lightbox = document.getElementById('lightbox');
    const lightboxImage = document.getElementById('lightboxImage');
    
    if (lightbox && lightboxImage) {
        let currentScale = 1.0;  // 当前缩放比例
        let isOriginalSize = false;
        
        // 移除 HTML 中的 onclick 属性，改用智能点击判断
        lightbox.removeAttribute('onclick');
        
        // 添加智能点击事件（区分点击和拖动）
        let clickStartX = 0;
        let clickStartY = 0;
        let clickStartTime = 0;
        
        lightbox.addEventListener('mousedown', (e) => {
            // 只处理背景点击，不处理图片点击
            if (e.target === lightbox) {
                clickStartX = e.clientX;
                clickStartY = e.clientY;
                clickStartTime = Date.now();
            }
        });
        
        lightbox.addEventListener('mouseup', (e) => {
            // 只处理背景点击
            if (e.target === lightbox) {
                const deltaX = Math.abs(e.clientX - clickStartX);
                const deltaY = Math.abs(e.clientY - clickStartY);
                const deltaTime = Date.now() - clickStartTime;
                
                // 判断是点击还是拖动
                // 如果移动距离小于 5px 且时间小于 200ms，认为是点击
                if (deltaX < 5 && deltaY < 5 && deltaTime < 200) {
                    closeLightbox();
                }
            }
        });
        
        lightbox.addEventListener('wheel', (e) => {
            // 只在 lightbox 显示时响应滚轮事件
            if (lightbox.style.display !== 'block') return;
            
            // 阻止默认滚动行为
            e.preventDefault();
            
            // Ctrl+滚轮：缩放图片（以鼠标位置为中心）
            if (e.ctrlKey) {
                const zoomSpeed = 0.1;
                const delta = e.deltaY > 0 ? -zoomSpeed : zoomSpeed;
                
                // 计算新的缩放比例
                let newScale = currentScale + delta;
                
                // 限制缩放范围：0.1x 到 5x
                newScale = Math.max(0.1, Math.min(5, newScale));
                
                if (newScale !== currentScale) {
                    // 获取图片的原始尺寸作为基准
                    const baseWidth = lightboxImage.naturalWidth;
                    const baseHeight = lightboxImage.naturalHeight;
                    
                    // 获取当前的拖动偏移量（必须先获取，因为它影响图片位置）
                    const transform = lightboxImage.style.transform;
                    let currentTranslateX = 0;
                    let currentTranslateY = 0;
                    
                    // 尝试匹配 calc 格式：translate(calc(-50% + Xpx), calc(-50% + Ypx))
                    const calcMatch = transform.match(/translate\(calc\(-50% \+ ([^p]+)px\), calc\(-50% \+ ([^p]+)px\)\)/);
                    if (calcMatch) {
                        currentTranslateX = parseFloat(calcMatch[1]) || 0;
                        currentTranslateY = parseFloat(calcMatch[2]) || 0;
                    }
                    
                    // 计算当前显示尺寸
                    const currentDisplayWidth = baseWidth * currentScale;
                    const currentDisplayHeight = baseHeight * currentScale;
                    
                    // 获取鼠标相对于视口的位置
                    const mouseViewportX = e.clientX;
                    const mouseViewportY = e.clientY;
                    
                    // 计算图片中心相对于视口的位置
                    // 图片中心 = 视口中心 + 拖动偏移量
                    const viewportCenterX = window.innerWidth / 2;
                    const viewportCenterY = window.innerHeight / 2;
                    const imageCenterX = viewportCenterX + currentTranslateX;
                    const imageCenterY = viewportCenterY + currentTranslateY;
                    
                    // 计算鼠标相对于图片中心的偏移（视口坐标系）
                    const mouseOffsetX = mouseViewportX - imageCenterX;
                    const mouseOffsetY = mouseViewportY - imageCenterY;
                    
                    // 鼠标在图片中的相对位置（-0.5 到 0.5，中心为0）
                    const relativeX = mouseOffsetX / currentDisplayWidth;
                    const relativeY = mouseOffsetY / currentDisplayHeight;
                    
                    // 计算新的显示尺寸
                    const newDisplayWidth = baseWidth * newScale;
                    const newDisplayHeight = baseHeight * newScale;
                    
                    // 计算尺寸变化
                    const deltaWidth = newDisplayWidth - currentDisplayWidth;
                    const deltaHeight = newDisplayHeight - currentDisplayHeight;
                    
                    // 计算需要的偏移量调整，使鼠标位置保持不变
                    // 鼠标在图片中的位置（相对于中心）需要保持不变
                    const offsetX = -deltaWidth * relativeX;
                    const offsetY = -deltaHeight * relativeY;
                    
                    // 更新缩放比例
                    currentScale = newScale;
                    
                    // 计算新的偏移量
                    const newTranslateX = currentTranslateX + offsetX;
                    const newTranslateY = currentTranslateY + offsetY;
                    
                    // 应用缩放和偏移
                    lightboxImage.style.maxWidth = 'none';
                    lightboxImage.style.maxHeight = 'none';
                    lightboxImage.style.width = 'auto';
                    lightboxImage.style.height = 'auto';
                    lightboxImage.style.left = '50%';
                    lightboxImage.style.top = '50%';
                    lightboxImage.style.transform = `translate(calc(-50% + ${newTranslateX}px), calc(-50% + ${newTranslateY}px)) scale(${currentScale})`;
                    lightboxImage.style.cursor = currentScale > 1.0 ? 'grab' : 'zoom-in';
                    isOriginalSize = currentScale >= 1.0;
                    
                    // 显示缩放提示
                    showZoomTip(`缩放: ${Math.round(currentScale * 100)}%`);
                }
            } 
            // 普通滚轮：切换图片
            else {
                // 向下滚动（deltaY > 0）切换到下一张
                // 向上滚动（deltaY < 0）切换到上一张
                if (e.deltaY > 0) {
                    navigateImage(1);  // 下一张
                } else if (e.deltaY < 0) {
                    navigateImage(-1); // 上一张
                }
            }
        }, { passive: false }); // passive: false 允许 preventDefault
        
        // 保存缩放状态供双击功能使用
        window.imageZoomState = {
            currentScale: () => currentScale,
            setScale: (scale) => { currentScale = scale; },
            isOriginalSize: () => isOriginalSize,
            setOriginalSize: (value) => { isOriginalSize = value; }
        };
    }
    
    // 双击图片放大到原始尺寸 + 拖动功能
    if (lightboxImage) {
        let isOriginalSize = false; // 跟踪当前是否为原始尺寸
        let isDragging = false;     // 是否正在拖动
        let startX = 0;             // 拖动起始 X 坐标
        let startY = 0;             // 拖动起始 Y 坐标
        let translateX = 0;         // 当前 X 偏移量
        let translateY = 0;         // 当前 Y 偏移量
        
        lightboxImage.addEventListener('dblclick', (e) => {
            e.stopPropagation();
            
            const zoomState = window.imageZoomState;
            
            if (!isOriginalSize) {
                // 获取双击位置相对于图片的坐标
                const rect = lightboxImage.getBoundingClientRect();
                const clickX = e.clientX - rect.left;
                const clickY = e.clientY - rect.top;
                
                // 计算双击位置在图片中的相对位置（0-1）
                const relativeX = clickX / rect.width;
                const relativeY = clickY / rect.height;
                
                // 切换到原始尺寸（100%）
                lightboxImage.style.maxWidth = 'none';
                lightboxImage.style.maxHeight = 'none';
                lightboxImage.style.width = 'auto';
                lightboxImage.style.height = 'auto';
                lightboxImage.style.cursor = 'grab';
                lightboxImage.style.position = 'absolute';
                lightboxImage.style.left = '50%';
                lightboxImage.style.top = '50%';
                
                // 计算放大后的图片尺寸
                const naturalWidth = lightboxImage.naturalWidth;
                const naturalHeight = lightboxImage.naturalHeight;
                
                // 计算需要的偏移量，使双击位置保持在鼠标下方
                // 双击位置在原始图片中的坐标
                const targetX = naturalWidth * relativeX;
                const targetY = naturalHeight * relativeY;
                
                // 计算偏移量：使目标点移动到鼠标位置
                // 鼠标位置相对于视口中心的偏移
                const viewportCenterX = window.innerWidth / 2;
                const viewportCenterY = window.innerHeight / 2;
                const mouseOffsetX = e.clientX - viewportCenterX;
                const mouseOffsetY = e.clientY - viewportCenterY;
                
                // 计算图片需要的偏移量
                // 目标：使图片上的 (targetX, targetY) 点移动到鼠标位置
                translateX = mouseOffsetX - (targetX - naturalWidth / 2);
                translateY = mouseOffsetY - (targetY - naturalHeight / 2);
                
                lightboxImage.style.transform = `translate(calc(-50% + ${translateX}px), calc(-50% + ${translateY}px)) scale(1)`;
                isOriginalSize = true;
                
                // 同步缩放状态
                if (zoomState) {
                    zoomState.setScale(1.0);
                    zoomState.setOriginalSize(true);
                }
                
                // 显示提示
                showZoomTip('已放大到原始尺寸 (100%)，可拖动查看');
            } else {
                // 恢复自适应尺寸
                lightboxImage.style.maxWidth = '90%';
                lightboxImage.style.maxHeight = '90%';
                lightboxImage.style.width = '';
                lightboxImage.style.height = '';
                lightboxImage.style.cursor = 'zoom-in';
                lightboxImage.style.position = 'absolute';
                lightboxImage.style.left = '50%';
                lightboxImage.style.top = '50%';
                
                // 重置偏移量
                translateX = 0;
                translateY = 0;
                lightboxImage.style.transform = 'translate(-50%, -50%)';
                isOriginalSize = false;
                
                // 同步缩放状态
                if (zoomState) {
                    zoomState.setScale(1.0);
                    zoomState.setOriginalSize(false);
                }
                
                // 显示提示
                showZoomTip('已恢复自适应尺寸');
            }
        });
        
        // 鼠标按下开始拖动
        lightboxImage.addEventListener('mousedown', (e) => {
            const zoomState = window.imageZoomState;
            const currentScale = zoomState ? zoomState.currentScale() : 1.0;
            
            // 只在放大状态下允许拖动
            if (!isOriginalSize && currentScale <= 1.0) return;
            
            isDragging = true;
            lightboxImage.style.cursor = 'grabbing';
            
            // 记录鼠标起始位置和当前图片偏移量
            startX = e.clientX;
            startY = e.clientY;
            
            // 保存拖动开始时的偏移量
            const transform = lightboxImage.style.transform;
            const match = transform.match(/translate\(calc\(-50% \+ ([^p]+)px\), calc\(-50% \+ ([^p]+)px\)\)/);
            
            if (match) {
                translateX = parseFloat(match[1]) || 0;
                translateY = parseFloat(match[2]) || 0;
            }
            
            e.preventDefault();
            e.stopPropagation();
        });
        
        // 鼠标移动时拖动图片
        document.addEventListener('mousemove', (e) => {
            if (!isDragging) return;
            
            e.preventDefault();
            
            // 计算鼠标移动的距离（相对于按下时的位置）
            const deltaX = e.clientX - startX;
            const deltaY = e.clientY - startY;
            
            // 新位置 = 拖动开始时的位置 + 鼠标移动距离
            const newTranslateX = translateX + deltaX;
            const newTranslateY = translateY + deltaY;
            
            // 获取当前缩放比例
            const zoomState = window.imageZoomState;
            const currentScale = zoomState ? zoomState.currentScale() : 1.0;
            
            // 应用新的位置（保持 -50%, -50% 的基础居中，然后加上拖动偏移）
            lightboxImage.style.transform = `translate(calc(-50% + ${newTranslateX}px), calc(-50% + ${newTranslateY}px)) scale(${currentScale})`;
        });
        
        // 鼠标松开停止拖动
        document.addEventListener('mouseup', (e) => {
            if (isDragging) {
                isDragging = false;
                
                // 计算最终位置并保存
                const deltaX = e.clientX - startX;
                const deltaY = e.clientY - startY;
                
                // 更新偏移量为最终位置
                translateX = translateX + deltaX;
                translateY = translateY + deltaY;
                
                if (isOriginalSize || (window.imageZoomState && window.imageZoomState.currentScale() > 1.0)) {
                    lightboxImage.style.cursor = 'grab';
                }
            }
        });
        
        // 设置初始光标样式
        lightboxImage.style.cursor = 'zoom-in';
        
        // 当切换图片时重置缩放状态
        const originalOpenLightbox = window.openLightbox;
        window.openLightbox = function(imageUrl, imageName) {
            originalOpenLightbox(imageUrl, imageName);
            
            // 重置缩放状态
            const img = document.getElementById('lightboxImage');
            const zoomState = window.imageZoomState;
            
            if (img) {
                img.style.maxWidth = '90%';
                img.style.maxHeight = '90%';
                img.style.width = '';
                img.style.height = '';
                img.style.cursor = 'zoom-in';
                img.style.position = 'absolute';
                img.style.left = '50%';
                img.style.top = '50%';
                img.style.transform = 'translate(-50%, -50%)';
                isOriginalSize = false;
                isDragging = false;
                
                // 重置缩放比例
                if (zoomState) {
                    zoomState.setScale(1.0);
                    zoomState.setOriginalSize(false);
                }
            }
        };
    }
}

// 显示缩放提示
function showZoomTip(message) {
    // 移除已存在的提示
    const existingTip = document.getElementById('zoomTip');
    if (existingTip) {
        existingTip.remove();
    }
    
    // 创建提示元素
    const tip = document.createElement('div');
    tip.id = 'zoomTip';
    tip.textContent = message;
    tip.style.cssText = `
        position: fixed;
        top: 80px;
        left: 50%;
        transform: translateX(-50%);
        background: rgba(0, 0, 0, 0.8);
        color: white;
        padding: 10px 20px;
        border-radius: 8px;
        font-size: 14px;
        z-index: 10002;
        animation: fadeInOut 2s ease-in-out;
    `;
    
    // 添加动画样式
    if (!document.getElementById('zoomTipStyle')) {
        const style = document.createElement('style');
        style.id = 'zoomTipStyle';
        style.textContent = `
            @keyframes fadeInOut {
                0% { opacity: 0; transform: translateX(-50%) translateY(-10px); }
                20% { opacity: 1; transform: translateX(-50%) translateY(0); }
                80% { opacity: 1; transform: translateX(-50%) translateY(0); }
                100% { opacity: 0; transform: translateX(-50%) translateY(-10px); }
            }
        `;
        document.head.appendChild(style);
    }
    
    document.body.appendChild(tip);
    
    // 2秒后自动移除
    setTimeout(() => {
        tip.remove();
    }, 2000);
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
}

function deleteCurrentImage() {
    const currentImage = state.visibleImages[state.currentImageIndex];
    if (!currentImage) return;
    
    if (confirm(`确定要从数据库中删除图片 "${currentImage.file_name}" 吗？\n\n⚠️ 注意：这只会删除数据库记录，不会删除 ImgBB 云端的图片。`)) {
        alert(`⚠️ 提示：\n\n本系统只管理数据库记录，不会删除 ImgBB 云端的图片。\n\n如需删除云端图片，请：\n1. 手动访问 ImgBB 网站\n2. 登录您的账号\n3. 在相册中删除图片`);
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
    
    if (!confirm(`确定要从数据库中删除相册 "${albumName}" 吗？\n\n该相册包含 ${imageCount} 张图片的记录。\n\n⚠️ 注意：这只会删除数据库记录，不会删除 ImgBB 云端的图片。`)) {
        return;
    }
    
    // 显示操作说明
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
        <h3 style="margin-bottom: 15px; color: #333;">删除相册 - 操作说明</h3>
        
        <div style="background: #fff3cd; padding: 15px; border-radius: 8px; margin-bottom: 20px; border-left: 4px solid #ffc107;">
            <p style="margin-bottom: 10px; font-weight: 600; color: #856404;">⚠️ 本系统只管理数据库记录</p>
            <p style="margin-bottom: 10px; line-height: 1.6; color: #856404;">删除相册只会删除数据库中的记录，不会删除 ImgBB 云端的图片。</p>
        </div>
        
        <div style="background: #f5f5f5; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
            <p style="margin-bottom: 10px; font-weight: 600; color: #333;">如需删除云端图片：</p>
            <ol style="margin-left: 20px; line-height: 1.8; color: #666;">
                <li>手动访问 ImgBB 网站</li>
                <li>登录您的账号</li>
                <li>在相册中删除图片</li>
            </ol>
        </div>
        
        <div style="background: #e7f3ff; padding: 15px; border-radius: 8px; margin-bottom: 20px; border-left: 4px solid #2196F3;">
            <p style="margin-bottom: 10px; font-weight: 600; color: #0d47a1;">方法 1：使用交互式脚本（推荐）</p>
            <div style="background: #f5f5f5; padding: 12px; border-radius: 6px; font-family: monospace; margin-top: 10px; color: #333;">
                python delete_album_interactive.py
            </div>
            <p style="margin-top: 8px; color: #666; font-size: 13px;">或双击运行：删除相册.bat</p>
        </div>
        
        <div style="background: #f0f0f0; padding: 15px; border-radius: 8px; margin-bottom: 20px;">
            <p style="margin-bottom: 10px; font-weight: 600; color: #333;">方法 2：使用命令行（相册名包含特殊字符时可能失败）</p>
            <div style="background: #fff; padding: 12px; border-radius: 6px; font-family: monospace; margin-top: 10px; color: #333; border: 1px solid #ddd;">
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
