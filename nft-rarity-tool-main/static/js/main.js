// DOM Elements
const form = document.getElementById('analyzerForm');
const imageUpload = document.getElementById('imageUpload');
const uploadArea = document.getElementById('uploadArea');
const previewContainer = document.getElementById('previewContainer');
const imagePreview = document.getElementById('imagePreview');
const removeImageBtn = document.getElementById('removeImage');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultsDiv = document.getElementById('results');
const errorDiv = document.getElementById('error');
const helpButton = document.getElementById('helpButton');
const helpModal = document.getElementById('helpModal');
const closeModal = document.getElementById('closeModal');

// Collection contract addresses
const contractAddresses = {
    'bayc': '0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D',
    'azuki': '0xED5AF388653567Af2F388E6224dC7C4b3241C544'
};

const collectionSlugs = {
    'bayc': 'boredapeyachtclub',
    'azuki': 'azuki'
};

// Initialize Carousels - CONTINUOUS LOOP VERSION
async function initCarousels() {
    const carousel1 = document.getElementById('carousel1');
    const carousel2 = document.getElementById('carousel2');
    
    if (!carousel1 || !carousel2) {
        console.error('Carousel containers not found');
        return;
    }
    
    console.log('Starting carousel initialization...');
    
    // Collect image paths
    const imagePaths = [];
    const collections = ['bayc', 'azuki'];
    
    // Generate paths for images 0-19
    collections.forEach(collection => {
        for (let i = 0; i < 20; i++) {
            imagePaths.push({
                collection: collection,
                id: i,
                src: `/static/nft-images/${collection}/${i}.png`
            });
        }
    });
    
    console.log('Testing', imagePaths.length, 'images...');
    
    // Test which images exist
    const validImages = [];
    
    for (const imgData of imagePaths) {
        const exists = await testImage(imgData.src);
        if (exists) {
            validImages.push(imgData);
        }
    }
    
    console.log('Found', validImages.length, 'valid images');
    
    if (validImages.length === 0) {
        console.warn('No images found, using placeholders');
        createPlaceholderCarousel(carousel1);
        createPlaceholderCarousel(carousel2);
        return;
    }
    
    // Shuffle images
    const shuffled = shuffleArray([...validImages]);
    
    // Need at least 10 images per carousel for smooth loop
    const minImages = 10;
    let carousel1Data = shuffled.slice(0, minImages);
    let carousel2Data = shuffled.slice(minImages, minImages * 2);
    
    // If not enough unique images, duplicate
    if (carousel1Data.length < minImages) {
        while (carousel1Data.length < minImages) {
            carousel1Data = [...carousel1Data, ...shuffled];
        }
        carousel1Data = carousel1Data.slice(0, minImages);
    }
    
    if (carousel2Data.length < minImages) {
        while (carousel2Data.length < minImages) {
            carousel2Data = [...carousel2Data, ...shuffled];
        }
        carousel2Data = carousel2Data.slice(0, minImages);
    }
    
    console.log('Creating carousels with', carousel1Data.length, 'and', carousel2Data.length, 'images');
    
    // Build carousels - duplicate content for seamless loop
    buildCarousel(carousel1, carousel1Data);
    buildCarousel(carousel2, carousel2Data);
    
    console.log('Carousels initialized successfully');
}


// Help Modal Functionality
helpButton.addEventListener('click', () => {
    helpModal.classList.add('active');
});

closeModal.addEventListener('click', () => {
    helpModal.classList.remove('active');
});

helpModal.addEventListener('click', (e) => {
    if (e.target === helpModal) {
        helpModal.classList.remove('active');
    }
});

function testImage(src) {
    return new Promise((resolve) => {
        const img = new Image();
        const timeout = setTimeout(() => {
            img.src = '';
            resolve(false);
        }, 2000);
        
        img.onload = () => {
            clearTimeout(timeout);
            resolve(true);
        };
        
        img.onerror = () => {
            clearTimeout(timeout);
            resolve(false);
        };
        
        img.src = src;
    });
}

function buildCarousel(container, imageData) {
    container.innerHTML = '';
    
    // Create a wrapper div for seamless looping
    const wrapper = document.createElement('div');
    wrapper.style.display = 'flex';
    wrapper.style.flexDirection = 'column';
    wrapper.style.gap = '20px';
    
    // Duplicate the images twice for seamless infinite scroll
    const allImages = [...imageData, ...imageData];
    
    allImages.forEach((data, index) => {
        const img = document.createElement('img');
        img.src = data.src;
        img.alt = `${data.collection.toUpperCase()} #${data.id}`;
        img.loading = index < 6 ? 'eager' : 'lazy';
        
        img.onerror = function() {
            // Fallback gradient
            const hue = data.collection === 'bayc' ? 280 : 160;
            this.style.background = `linear-gradient(135deg, 
                hsl(${hue}, 100%, 40%), 
                hsl(${hue + 40}, 100%, 30%))`;
            this.style.minHeight = '300px';
            this.style.display = 'flex';
            this.style.alignItems = 'center';
            this.style.justifyContent = 'center';
            this.style.color = 'rgba(255, 255, 255, 0.2)';
            this.style.fontSize = '1.2rem';
            this.textContent = `#${data.id}`;
        };
        
        wrapper.appendChild(img);
    });
    
    container.appendChild(wrapper);
}

function createPlaceholderCarousel(container) {
    container.innerHTML = '';
    
    const wrapper = document.createElement('div');
    wrapper.style.display = 'flex';
    wrapper.style.flexDirection = 'column';
    wrapper.style.gap = '20px';
    
    const colors = [
        ['#9945FF', '#14F195'],
        ['#FF6B9D', '#9945FF'],
        ['#14F195', '#FF6B9D'],
    ];
    
    // 10 items, duplicated for seamless loop
    for (let repeat = 0; repeat < 2; repeat++) {
        for (let i = 0; i < 10; i++) {
            const div = document.createElement('div');
            const colorPair = colors[i % colors.length];
            
            div.style.width = '100%';
            div.style.aspectRatio = '3/4';
            div.style.background = `linear-gradient(135deg, ${colorPair[0]}, ${colorPair[1]})`;
            div.style.borderRadius = '16px';
            div.style.border = '2px solid #2D2E47';
            div.style.display = 'flex';
            div.style.alignItems = 'center';
            div.style.justifyContent = 'center';
            div.style.color = 'rgba(255, 255, 255, 0.2)';
            div.style.fontSize = '2rem';
            div.style.fontWeight = '700';
            div.textContent = '◆';
            div.style.flexShrink = '0';
            
            wrapper.appendChild(div);
        }
    }
    
    container.appendChild(wrapper);
}

function shuffleArray(array) {
    const shuffled = [...array];
    for (let i = shuffled.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
    }
    return shuffled;
}

// Image Upload Handling
imageUpload.addEventListener('change', handleImageSelect);
removeImageBtn.addEventListener('click', removeImage);

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        imageUpload.files = files;
        handleImageSelect();
    }
});

function handleImageSelect() {
    const file = imageUpload.files[0];
    
    if (file) {
        const validTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/webp'];
        if (!validTypes.includes(file.type)) {
            showError('Please upload a valid image file (PNG, JPG, GIF, or WEBP)');
            return;
        }
        
        if (file.size > 16 * 1024 * 1024) {
            showError('File size must be less than 16MB');
            return;
        }
        
        const reader = new FileReader();
        reader.onload = (e) => {
            imagePreview.src = e.target.result;
            uploadArea.querySelector('.upload-content').style.display = 'none';
            previewContainer.style.display = 'block';
        };
        reader.readAsDataURL(file);
        
        hideError();
    }
}

function removeImage() {
    imageUpload.value = '';
    imagePreview.src = '';
    uploadArea.querySelector('.upload-content').style.display = 'block';
    previewContainer.style.display = 'none';
    hideResults();
    hideError();
}

// Form Submission
form.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const collection = document.getElementById('collection').value;
    const file = imageUpload.files[0];
    
    if (!collection) {
        showError('Please select a collection');
        return;
    }
    
    if (!file) {
        showError('Please upload an image');
        return;
    }
    
    setLoading(true);
    hideError();
    hideResults();
    
    const formData = new FormData();
    formData.append('image', file);
    formData.append('collection', collection);
    
    try {
        const response = await fetch('/api/analyze', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok && data.success) {
            displayResults(data, collection);
        } else {
            showError(data.error || 'Failed to analyze NFT. Please try again.');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Network error. Please check your connection and try again.');
    } finally {
        setLoading(false);
    }
});

function displayResults(data, collection) {
    const nft = data.nft;
    const collectionData = data.collection;
    
    document.getElementById('nftName').textContent = nft.name;
    
    const confidenceBadge = document.getElementById('confidenceBadge');
    confidenceBadge.textContent = `${data.match_confidence} Confidence`;
    confidenceBadge.className = `confidence-badge ${data.match_confidence.toLowerCase()}`;
    
    document.getElementById('rarityScore').textContent = nft.rarity_score.toFixed(2);
    document.getElementById('rankValue').textContent = `#${nft.rank} / ${nft.total_supply}`;
    document.getElementById('percentileValue').textContent = `${nft.percentile}%`;
    
    const contractAddress = contractAddresses[collection];
    const collectionSlug = collectionSlugs[collection];
    
    const viewOnOpensea = document.getElementById('viewOnOpensea');
    const viewCollection = document.getElementById('viewCollection');
    
    if (contractAddress && nft.token_id) {
        viewOnOpensea.href = `https://opensea.io/assets/ethereum/${contractAddress}/${nft.token_id}`;
    }
    
    if (collectionSlug) {
        viewCollection.href = `https://opensea.io/collection/${collectionSlug}`;
    }
    
    const traitsContainer = document.getElementById('traitsContainer');
    traitsContainer.innerHTML = '';
    
    nft.trait_scores.forEach(trait => {
        const traitDiv = document.createElement('div');
        traitDiv.className = 'trait-item';
        traitDiv.innerHTML = `
            <span class="trait-name">${trait.trait}</span>
            <div class="trait-info">
                <span class="trait-score">${trait.score}</span>
                <span class="trait-frequency">${trait.frequency}</span>
            </div>
        `;
        traitsContainer.appendChild(traitDiv);
    });
    
    const statsContainer = document.getElementById('collectionStats');
    statsContainer.innerHTML = `
        <div class="stat-item">
            <span class="stat-label">Collection</span>
            <span class="stat-value">${collectionData.name}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Avg Score</span>
            <span class="stat-value">${collectionData.avg_score}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Max Score</span>
            <span class="stat-value">${collectionData.max_score}</span>
        </div>
        <div class="stat-item">
            <span class="stat-label">Min Score</span>
            <span class="stat-value">${collectionData.min_score}</span>
        </div>
    `;
    
    resultsDiv.style.display = 'block';
    resultsDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function setLoading(isLoading) {
    const btnText = analyzeBtn.querySelector('.btn-text');
    const btnLoader = analyzeBtn.querySelector('.btn-loader');
    
    if (isLoading) {
        btnText.style.display = 'none';
        btnLoader.style.display = 'flex';
        analyzeBtn.disabled = true;
    } else {
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
        analyzeBtn.disabled = false;
    }
}

function showError(message) {
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';
    errorDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideError() {
    errorDiv.style.display = 'none';
}

function hideResults() {
    resultsDiv.style.display = 'none';
}

// Initialize
window.addEventListener('DOMContentLoaded', () => {
    console.log('DOM loaded');
    hideResults();
    hideError();
    initCarousels();
});