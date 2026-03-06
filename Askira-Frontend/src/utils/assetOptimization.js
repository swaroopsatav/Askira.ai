// Asset Optimization Utilities
// This file provides utilities for optimizing asset loading

/**
 * Image loading optimization
 * 
 * This utility helps with lazy loading images and implementing
 * responsive image loading strategies.
 */

// Network condition detection
const getNetworkInfo = () => {
  const connection = navigator.connection || 
                    navigator.mozConnection || 
                    navigator.webkitConnection;

  if (connection) {
    return {
      effectiveType: connection.effectiveType, // 4g, 3g, 2g, slow-2g
      downlink: connection.downlink, // Mbps
      rtt: connection.rtt, // Round trip time in ms
      saveData: connection.saveData // Data saver enabled
    };
  }

  return {
    effectiveType: '4g', // Default to 4g
    downlink: 10, // Default to 10 Mbps
    rtt: 50, // Default to 50ms
    saveData: false // Default to no data saver
  };
};

// Detect if the user is on a slow connection
const isSlowConnection = () => {
  const { effectiveType, saveData } = getNetworkInfo();
  return effectiveType === 'slow-2g' || 
         effectiveType === '2g' || 
         (effectiveType === '3g' && saveData);
};

// Detect if the user has data saver enabled
const isDataSaverEnabled = () => {
  return getNetworkInfo().saveData;
};

// Lazy load images that are not in the viewport with adaptive loading
export const setupLazyLoading = () => {
  // Get network conditions
  const networkInfo = getNetworkInfo();
  const slowConnection = isSlowConnection();
  const dataSaver = isDataSaverEnabled();

  // Adjust rootMargin based on network conditions
  // For fast connections, preload images before they enter the viewport
  // For slow connections, only load when they're well into the viewport
  const rootMargin = slowConnection ? '0px' : '200px 0px';

  if ('IntersectionObserver' in window) {
    const lazyLoadObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const lazyElement = entry.target;

          // Handle background images
          if (lazyElement.classList.contains('lazy-background')) {
            if (dataSaver && lazyElement.dataset.backgroundLowQuality) {
              lazyElement.style.backgroundImage = `url(${lazyElement.dataset.backgroundLowQuality})`;
            } else if (lazyElement.dataset.background) {
              lazyElement.style.backgroundImage = `url(${lazyElement.dataset.background})`;
            }
            lazyElement.classList.add('loaded');
            observer.unobserve(lazyElement);
          } 
          // Handle regular images
          else if (lazyElement.tagName === 'IMG') {
            // For data saver mode, maybe load lower quality images
            if (dataSaver && lazyElement.dataset.srcLowQuality) {
              lazyElement.src = lazyElement.dataset.srcLowQuality;
            } else if (lazyElement.dataset.src) {
              lazyElement.src = lazyElement.dataset.src;
            }

            // Handle srcset with network-aware loading
            if (lazyElement.dataset.srcset) {
              if (slowConnection && lazyElement.dataset.srcsetLowQuality) {
                lazyElement.srcset = lazyElement.dataset.srcsetLowQuality;
              } else {
                lazyElement.srcset = lazyElement.dataset.srcset;
              }
            }

            // Add loaded class for CSS transitions
            lazyElement.classList.add('loaded');

            // Track image load performance
            if (window.reportPerformanceMetric) {
              // Use the Performance API to measure image load time
              const imgUrl = lazyElement.src;
              const imgPerformance = performance.getEntriesByName(imgUrl);

              if (imgPerformance.length > 0) {
                window.reportPerformanceMetric({
                  name: 'IMAGE_LOAD_TIME',
                  value: imgPerformance[0].duration,
                  url: imgUrl,
                  networkType: networkInfo.effectiveType
                });
              }
            }

            // Stop observing the image
            observer.unobserve(lazyElement);
          }
        }
      });
    }, {
      rootMargin,
      threshold: slowConnection ? 0.5 : 0.1 // Higher threshold for slow connections
    });

    // Target all images with data-src attribute
    const lazyImages = document.querySelectorAll('img[data-src]');
    lazyImages.forEach(img => {
      // Set native loading attribute based on image priority and network
      if (img.dataset.priority === 'high') {
        img.loading = 'eager'; // Load high priority images immediately
      } else if (slowConnection) {
        img.loading = 'lazy'; // Use browser's native lazy loading on slow connections
      }

      lazyLoadObserver.observe(img);
    });

    // Also lazy load background images
    const lazyBackgrounds = document.querySelectorAll('.lazy-background');
    lazyBackgrounds.forEach(element => {
      lazyLoadObserver.observe(element);
    });

    // Detect when network conditions change and update loading strategy
    if (navigator.connection) {
      navigator.connection.addEventListener('change', () => {
        // Re-evaluate network conditions
        const newNetworkInfo = getNetworkInfo();
        console.info('Network conditions changed:', newNetworkInfo);

        // Could update loading strategy for not-yet-loaded images here
        // For simplicity, we'll just log the change
      });
    }
  } else {
    // Fallback for browsers that don't support IntersectionObserver
    // Load all images immediately, but still respect data saver mode
    const lazyImages = document.querySelectorAll('img[data-src]');
    lazyImages.forEach(img => {
      if (dataSaver && img.dataset.srcLowQuality) {
        img.src = img.dataset.srcLowQuality;
      } else if (img.dataset.src) {
        img.src = img.dataset.src;
      }

      if (dataSaver && img.dataset.srcsetLowQuality) {
        img.srcset = img.dataset.srcsetLowQuality;
      } else if (img.dataset.srcset) {
        img.srcset = img.dataset.srcset;
      }

      img.classList.add('loaded');
    });

    // Load background images
    const lazyBackgrounds = document.querySelectorAll('.lazy-background');
    lazyBackgrounds.forEach(element => {
      if (dataSaver && element.dataset.backgroundLowQuality) {
        element.style.backgroundImage = `url(${element.dataset.backgroundLowQuality})`;
      } else if (element.dataset.background) {
        element.style.backgroundImage = `url(${element.dataset.background})`;
      }
      element.classList.add('loaded');
    });
  }
};

/**
 * Create a responsive image component with lazy loading and adaptive quality
 * 
 * @param {string} src - The image source URL
 * @param {string} alt - Alt text for the image
 * @param {Object} options - Additional options
 * @returns {Object} - Props for an img element
 */
export const getResponsiveImageProps = (src, alt, options = {}) => {
  const {
    sizes = '100vw', // Default sizes attribute
    className = '',
    width,
    height,
    loading = 'lazy', // Use browser's native lazy loading
    placeholder = 'data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 3"%3E%3C/svg%3E',
    fetchPriority = 'auto', // Use 'high' for LCP images
    lowQualitySrc = '', // Low quality version for slow connections
    priority = 'low', // 'high', 'medium', 'low'
    lazyLoadThreshold = 0.1 // Intersection observer threshold
  } = options;

  // Check network conditions
  const slowConnection = isSlowConnection();
  const dataSaver = isDataSaverEnabled();

  // Determine appropriate loading strategy
  const loadingStrategy = priority === 'high' ? 'eager' : (slowConnection ? 'lazy' : loading);
  const actualFetchPriority = priority === 'high' ? 'high' : fetchPriority;

  // Generate srcset for responsive images with network awareness
  const generateSrcSet = (quality = 'high') => {
    if (options.srcset) return options.srcset;
    if (quality === 'low' && options.srcsetLowQuality) return options.srcsetLowQuality;

    // If no custom srcset is provided, generate one based on the src
    if (options.generateSrcSet === false) return undefined;

    // Determine appropriate widths based on network conditions
    let widths = [320, 640, 960, 1280, 1920];

    // For slow connections or data saver, use fewer and smaller sizes
    if (slowConnection || dataSaver) {
      widths = [320, 640, 960];
    }

    const baseUrl = src.split('?')[0]; // Remove any existing query params

    // Quality parameter based on network conditions
    const qualityParam = (slowConnection || dataSaver) ? '&q=60' : '&q=80';

    // Check if we can use modern formats like WebP or AVIF
    if (options.useModernFormats !== false) {
      // For browsers that support image format negotiation via Accept header
      return widths
        .map(w => `${baseUrl}?w=${w}${qualityParam}&format=auto ${w}w`)
        .join(', ');
    }

    return widths
      .map(w => `${baseUrl}?w=${w}${qualityParam} ${w}w`)
      .join(', ');
  };

  // Generate a picture element with multiple sources for modern formats
  if (options.usePictureElement) {
    // This will be handled by the component that uses these props
    return {
      sources: [
        // AVIF format (best compression, modern browsers)
        {
          type: 'image/avif',
          srcSet: generateSrcSet().replace(/format=auto/g, 'format=avif'),
          sizes,
          media: slowConnection ? '(min-width: 640px)' : undefined // Only use AVIF for larger screens on slow connections
        },
        // WebP format (good compression, wide support)
        {
          type: 'image/webp',
          srcSet: generateSrcSet().replace(/format=auto/g, 'format=webp'),
          sizes
        }
      ],
      // Fallback image props
      img: {
        src: placeholder,
        'data-src': slowConnection && lowQualitySrc ? lowQualitySrc : src,
        'data-src-low-quality': lowQualitySrc,
        'data-srcset': generateSrcSet(),
        'data-srcset-low-quality': generateSrcSet('low'),
        'data-priority': priority,
        alt,
        className: `responsive-image ${className}`,
        width,
        height,
        loading: loadingStrategy,
        sizes,
        fetchPriority: actualFetchPriority,
        onLoad: (e) => {
          e.target.classList.add('loaded');
          if (options.onLoad) options.onLoad(e);

          // Track image load performance
          if (window.reportPerformanceMetric && e.target.complete) {
            window.reportPerformanceMetric({
              name: 'IMAGE_LOADED',
              value: e.target.naturalWidth * e.target.naturalHeight, // Image size in pixels
              src: e.target.src,
              width: e.target.naturalWidth,
              height: e.target.naturalHeight,
              networkType: getNetworkInfo().effectiveType
            });
          }
        }
      }
    };
  }

  // Standard img element props with network-aware enhancements
  return {
    src: placeholder, // Start with placeholder
    'data-src': slowConnection && lowQualitySrc ? lowQualitySrc : src, // Use low quality on slow connections
    'data-src-low-quality': lowQualitySrc,
    'data-srcset': generateSrcSet(),
    'data-srcset-low-quality': generateSrcSet('low'),
    'data-priority': priority,
    alt,
    className: `responsive-image ${className}`,
    width,
    height,
    loading: loadingStrategy,
    sizes,
    fetchPriority: actualFetchPriority,
    onLoad: (e) => {
      // Add loaded class when image loads
      e.target.classList.add('loaded');
      // Call custom onLoad if provided
      if (options.onLoad) options.onLoad(e);

      // Track image load performance
      if (window.reportPerformanceMetric && e.target.complete) {
        window.reportPerformanceMetric({
          name: 'IMAGE_LOADED',
          value: e.target.naturalWidth * e.target.naturalHeight, // Image size in pixels
          src: e.target.src,
          width: e.target.naturalWidth,
          height: e.target.naturalHeight,
          networkType: getNetworkInfo().effectiveType
        });
      }
    }
  };
};

// Check if we're in a browser environment
const isBrowser = typeof window !== 'undefined' && typeof document !== 'undefined';

/**
 * Optimize asset loading
 */
export const optimizeAssets = () => {
  // Only run in production and in browser
  if (!isBrowser || process.env.NODE_ENV !== 'production') {
    return;
  }

  try {
    // Lazy load non-critical images
    if ('loading' in HTMLImageElement.prototype) {
      const images = document.querySelectorAll('img[loading="lazy"]:not([data-optimized])');
      images.forEach(img => {
        try {
          img.loading = 'lazy';
          // Mark as optimized to avoid duplicate processing
          img.setAttribute('data-optimized', 'true');
        } catch (error) {
          console.debug('Error optimizing image:', error);
        }
      });
    }
    
    // Preload critical images
    const criticalImages = [
      // Add paths to critical images here
    ];
    
    criticalImages.forEach(imageUrl => {
      try {
        // Skip if already preloaded
        if (document.querySelector(`link[href="${imageUrl}"][rel="preload"]`)) {
          return;
        }
        
        const link = document.createElement('link');
        link.rel = 'preload';
        link.as = 'image';
        link.href = imageUrl;
        link.fetchpriority = 'high';
        document.head.appendChild(link);
      } catch (error) {
        console.debug('Error preloading image:', imageUrl, error);
      }
    });

    // Preload critical JS
    const criticalScripts = [
      'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/gsap.min.js',
      'https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.2/ScrollTrigger.min.js'
    ];

    criticalScripts.forEach(scriptUrl => {
      try {
        // Skip if already preloaded
        if (document.querySelector(`link[href="${scriptUrl}"][rel="preload"]`)) {
          return;
        }
        
        const link = document.createElement('link');
        link.rel = 'preload';
        link.as = 'script';
        link.href = scriptUrl;
        link.crossOrigin = 'anonymous';
        document.head.appendChild(link);
      } catch (error) {
        console.debug('Error preloading script:', scriptUrl, error);
      }
    });

    // Add resource hints for external domains
    const preconnectDomains = [
      'https://cdn.jsdelivr.net',
      'https://cdnjs.cloudflare.com'
    ];

    preconnectDomains.forEach(domain => {
      try {
        // Skip if already connected
        if (document.querySelector(`link[href="${domain}"][rel="preconnect"]`)) {
          return;
        }
        
        const link = document.createElement('link');
        link.rel = 'preconnect';
        link.href = domain;
        link.crossOrigin = 'anonymous';
        document.head.appendChild(link);
      } catch (error) {
        console.debug('Error adding preconnect for domain:', domain, error);
      }
    });
  } catch (error) {
    console.error('Error in asset optimization:', error);
  }
};

/**
 * Add resource hints for third-party domains
 * 
 * @param {Array} domains - Array of domains to add resource hints for
 */
export const addResourceHints = (domains = []) => {
  if (!domains.length) {
    // Default domains that most sites use
    domains = [
      'https://fonts.googleapis.com',
      'https://fonts.gstatic.com',
      'https://cdn.jsdelivr.net',
      'https://unpkg.com',
      'https://www.google-analytics.com',
      'https://www.googletagmanager.com'
    ];
  }

  domains.forEach(domain => {
    // Add DNS prefetch for all domains
    const dnsPrefetch = document.createElement('link');
    dnsPrefetch.rel = 'dns-prefetch';
    dnsPrefetch.href = domain;
    document.head.appendChild(dnsPrefetch);

    // Add preconnect for critical domains
    // This establishes early connections including DNS, TCP, and TLS
    const preconnect = document.createElement('link');
    preconnect.rel = 'preconnect';
    preconnect.href = domain;
    preconnect.crossOrigin = 'anonymous';
    document.head.appendChild(preconnect);
  });
};

/**
 * Dynamically detect critical path resources
 * 
 * This analyzes the current page to determine which resources are critical
 * for the initial render and preloads them.
 */
export const detectCriticalResources = () => {
  // Use Performance API to get resources loaded so far
  if (performance && performance.getEntriesByType) {
    const resources = performance.getEntriesByType('resource');

    // Sort resources by when they started loading (earlier = more critical)
    const sortedResources = resources.sort((a, b) => a.startTime - b.startTime);

    // Take the first N resources as critical (these loaded first)
    const criticalResources = sortedResources.slice(0, 5).map(entry => entry.name);

    // Preload these resources on subsequent page loads
    preloadCriticalAssets(criticalResources);

    // Store in localStorage for future visits
    try {
      localStorage.setItem('criticalResources', JSON.stringify(criticalResources));
    } catch (e) {
      console.warn('Failed to store critical resources in localStorage', e);
    }

    return criticalResources;
  }

  return [];
};

/**
 * Preload critical assets
 * 
 * @param {Array} assets - Array of asset URLs to preload
 * @param {Object} options - Additional options
 */
export const preloadCriticalAssets = (assets, options = {}) => {
  if (!assets || !assets.length) return;

  // Prioritize assets - load most critical first
  const prioritizedAssets = [...assets].sort((a, b) => {
    // Prioritize CSS and fonts over images
    const aExt = a.split('.').pop().toLowerCase();
    const bExt = b.split('.').pop().toLowerCase();

    // CSS is highest priority
    if (aExt === 'css' && bExt !== 'css') return -1;
    if (bExt === 'css' && aExt !== 'css') return 1;

    // Fonts are next highest priority
    const aIsFont = ['woff', 'woff2', 'ttf', 'otf'].includes(aExt);
    const bIsFont = ['woff', 'woff2', 'ttf', 'otf'].includes(bExt);
    if (aIsFont && !bIsFont) return -1;
    if (bIsFont && !aIsFont) return 1;

    // Then critical JS
    if (aExt === 'js' && bExt !== 'js') return -1;
    if (bExt === 'js' && aExt !== 'js') return 1;

    return 0;
  });

  // Use requestIdleCallback for non-critical assets if available
  const useIdleCallback = options.useIdleCallback !== false && 'requestIdleCallback' in window;

  // Split assets into critical and non-critical
  const criticalAssets = prioritizedAssets.slice(0, options.criticalCount || 5);
  const nonCriticalAssets = prioritizedAssets.slice(options.criticalCount || 5);

  // Load critical assets immediately
  criticalAssets.forEach(asset => createPreloadLink(asset));

  // Load non-critical assets during idle time
  if (useIdleCallback && nonCriticalAssets.length) {
    window.requestIdleCallback(() => {
      nonCriticalAssets.forEach(asset => createPreloadLink(asset));
    });
  } else {
    // Fallback - load after a short delay
    setTimeout(() => {
      nonCriticalAssets.forEach(asset => createPreloadLink(asset));
    }, 200);
  }
};

/**
 * Create a preload link element
 * 
 * @param {string} asset - Asset URL to preload
 */
const createPreloadLink = (asset) => {
  const link = document.createElement('link');
  link.rel = 'preload';

  // Determine the as attribute based on file extension
  const fileExtension = asset.split('.').pop().toLowerCase();
  if (['jpg', 'jpeg', 'png', 'gif', 'webp', 'svg', 'avif'].includes(fileExtension)) {
    link.as = 'image';
  } else if (['css'].includes(fileExtension)) {
    link.as = 'style';
  } else if (['js'].includes(fileExtension)) {
    link.as = 'script';
  } else if (['woff', 'woff2', 'ttf', 'otf'].includes(fileExtension)) {
    link.as = 'font';
    link.crossOrigin = 'anonymous';
  }

  link.href = asset;
  document.head.appendChild(link);
};

/**
 * Prefetch resources that will likely be needed soon
 * Less urgent than preload, but still important for performance
 * 
 * @param {Array} resources - Array of resource URLs to prefetch
 */
export const prefetchResources = (resources) => {
  if (!resources || !resources.length) return;

  // Use requestIdleCallback if available
  if ('requestIdleCallback' in window) {
    window.requestIdleCallback(() => {
      resources.forEach(resource => {
        const link = document.createElement('link');
        link.rel = 'prefetch';
        link.href = resource;
        document.head.appendChild(link);
      });
    });
  } else {
    // Fallback - prefetch after a delay
    setTimeout(() => {
      resources.forEach(resource => {
        const link = document.createElement('link');
        link.rel = 'prefetch';
        link.href = resource;
        document.head.appendChild(link);
      });
    }, 1000);
  }
};

/**
 * Cache assets in the browser cache
 * 
 * @param {Array} assets - Array of asset URLs to cache
 */
export const cacheAssets = (assets) => {
  if (!('caches' in window)) return;

  // Open a cache for our assets
  caches.open('askira-assets-v1').then(cache => {
    // Add all assets to the cache
    cache.addAll(assets).catch(err => {
      console.warn('Failed to cache assets', err);
    });
  });
};

/**
 * Initialize all asset optimization features
 */
export const initAssetOptimization = () => {
  // Setup lazy loading for images
  if (document.readyState === 'complete') {
    setupLazyLoading();
  } else {
    window.addEventListener('load', setupLazyLoading);
  }

  // Optimize font loading
  optimizeFontLoading();

  // Add resource hints for third-party domains
  addResourceHints();

  // Try to load critical resources from localStorage
  let criticalAssets = [];
  try {
    const storedResources = localStorage.getItem('criticalResources');
    if (storedResources) {
      criticalAssets = JSON.parse(storedResources);
    }
  } catch (e) {
    console.warn('Failed to load critical resources from localStorage', e);
  }

  // If no stored critical resources, use default ones
  if (!criticalAssets.length) {
    criticalAssets = [
      '/assets/logo.svg',
      '/assets/fonts/main-font.woff2',
      '/assets/css/critical.css'
    ];
  }

  // Preload critical assets
  preloadCriticalAssets(criticalAssets, { criticalCount: 5 });

  // Prefetch resources that will likely be needed soon
  const resourcesToPrefetch = [
    '/assets/images/hero-background.webp',
    '/assets/js/non-critical.js'
  ];

  prefetchResources(resourcesToPrefetch);

  // Add support for native lazy loading where available
  if ('loading' in HTMLImageElement.prototype) {
    document.querySelectorAll('img[loading="lazy"]').forEach(img => {
      // If the browser supports native lazy loading, we can use the src directly
      if (img.dataset.src) {
        img.src = img.dataset.src;
        delete img.dataset.src;
      }

      if (img.dataset.srcset) {
        img.srcset = img.dataset.srcset;
        delete img.dataset.srcset;
      }
    });
  }

  // After the page has loaded, detect critical resources for future visits
  window.addEventListener('load', () => {
    // Use requestIdleCallback to avoid blocking the main thread
    if ('requestIdleCallback' in window) {
      window.requestIdleCallback(() => {
        detectCriticalResources();
      });
    } else {
      // Fallback to setTimeout
      setTimeout(() => {
        detectCriticalResources();
      }, 2000);
    }
  });
};
