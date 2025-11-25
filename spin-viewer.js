class Spinner360 {
    constructor(elementId, config) {
        this.img = document.getElementById(elementId);
        this.viewer = document.getElementById(this.img.parentElement.id); // Get parent container
        this.config = config;
        
        this.currentFrame = 0;
        this.isDragging = false;
        this.startX = 0;
        this.lastFrame = 0;
        
        // Initialize background size based on columns (e.g., 5 cols -> 500%)
        this.img.style.backgroundSize = `${config.cols * 100}%`;
        
        this.initListeners();
    }

    initListeners() {
        // Unified handler for mouse and touch start
        const startHandler = (e) => {
            // Prevent default drag events on image itself
            e.preventDefault(); 
            this.isDragging = true;
            this.startX = e.clientX || e.touches[0].clientX;
            this.lastFrame = this.currentFrame;
        };

        // Mouse and Touch Start
        this.viewer.addEventListener('mousedown', startHandler);
        this.viewer.addEventListener('touchstart', startHandler);

        // Mouse and Touch Move (attached to window for smoother dragging)
        window.addEventListener('mousemove', (e) => this.move(e.clientX));
        window.addEventListener('touchmove', (e) => this.move(e.touches[0].clientX));

        // Mouse and Touch End
        window.addEventListener('mouseup', () => this.isDragging = false);
        window.addEventListener('touchend', () => this.isDragging = false);
    }

    move(x) {
        if (!this.isDragging) return;

        // Higher number = slower rotation (less sensitive)
        const SENSITIVITY = 10; 
        const change = Math.floor((x - this.startX) / SENSITIVITY); 
        
        // Calculate new frame index with wrapping (360 effect)
        let next = (this.lastFrame - change) % this.config.totalFrames;
        if (next < 0) next += this.config.totalFrames;
        
        if (next !== this.currentFrame) {
            this.currentFrame = next;
            this.updateView();
        }
    }

    updateView() {
        const col = this.currentFrame % this.config.cols;
        const row = Math.floor(this.currentFrame / this.config.cols);
        
        // Calculate X percentage position
        const xPos = (col / (this.config.cols - 1)) * 100;
        
        // Calculate Y percentage position
        const rows = Math.ceil(this.config.totalFrames / this.config.cols);
        const yPos = rows > 1 ? (row / (rows - 1)) * 100 : 0;

        this.img.style.backgroundPosition = `${xPos}% ${yPos}%`;
    }
}

// Function to fetch config and initialize the spinner
function loadConfigAndRun(viewerId, imageId, configUrl, imageUrl) {
    document.getElementById(viewerId).style.opacity = 0; // Hide until loaded

    fetch(configUrl)
        .then(response => {
            if (!response.ok) throw new Error(`Status ${response.status}: Config file not found.`);
            return response.json();
        })
        .then(config => {
            const imgElement = document.getElementById(imageId);
            imgElement.style.backgroundImage = `url('${imageUrl}')`;

            // Check if image loads before initializing spinner
            const tempImg = new Image();
            tempImg.onload = () => {
                new Spinner360(imageId, config);
                document.getElementById(viewerId).style.opacity = 1; // Show viewer
            };
            tempImg.onerror = () => {
                console.error("Error loading sprite sheet. Check URL/path.");
            }
            tempImg.src = imageUrl;
            
        })
        .catch(error => {
            console.error("Initialization Error:", error);
        });
}