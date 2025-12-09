/**
 * Twitter Wrapped 2025 - Main Application
 * Handles file upload, API communication, and results display
 */

// Configuration
const API_URL = 'http://localhost:5005/api';
const TARGET_YEAR = 2024;

// State
let analysisResults = null;

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    initializeFileUpload();
});

/**
 * Initialize file upload functionality
 */
function initializeFileUpload() {
    const uploadZone = document.getElementById('uploadZone');
    const fileInput = document.getElementById('fileInput');

    // Drag and drop
    uploadZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadZone.classList.add('drag-over');
    });

    uploadZone.addEventListener('dragleave', () => {
        uploadZone.classList.remove('drag-over');
    });

    uploadZone.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadZone.classList.remove('drag-over');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFileSelect(files[0]);
        }
    });

    // File input
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });
}

/**
 * Handle file selection
 */
function handleFileSelect(file) {
    if (!file.name.endsWith('.zip')) {
        alert('Lütfen bir ZIP dosyası seçin!');
        return;
    }

    // Show processing screen
    showSection('processing');

    // Start upload and analysis
    uploadAndAnalyze(file);
}

/**
 * Upload file to API and analyze
 */
async function uploadAndAnalyze(file) {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('year', TARGET_YEAR);

    updateProcessingStatus('Dosya yükleniyor...', 10);

    try {
        const response = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            body: formData
        });

        updateProcessingStatus('Veriler işleniyor...', 50);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Analiz sırasında bir hata oluştu');
        }

        updateProcessingStatus('Sonuçlar hazırlanıyor...', 90);

        const data = await response.json();
        analysisResults = data;

        updateProcessingStatus('Tamamlandı!', 100);

        // Wait a moment then show results
        setTimeout(() => {
            displayResults(data);
        }, 500);

    } catch (error) {
        console.error('Error:', error);
        alert(`Hata: ${error.message}\n\nLütfen Twitter arşiv dosyanızın doğru olduğundan emin olun.`);
        showSection('landing');
    }
}

/**
 * Update processing status
 */
function updateProcessingStatus(status, progress) {
    document.getElementById('processingStatus').textContent = status;
    document.getElementById('progressFill').style.width = `${progress}%`;
}

/**
 * Display analysis results
 */
function displayResults(data) {
    // Show results section
    showSection('results');

    // Populate data with animation delay
    setTimeout(() => displayPersonality(data.personality), 100);
    setTimeout(() => displayMetrics(data.metrics), 300);
    setTimeout(() => displayNetwork(data.network), 500);
    setTimeout(() => displayContent(data.content), 700);
    setTimeout(() => displayTiming(data.timing), 900);
    setTimeout(() => displaySpecialMoments(data), 1100);
}

/**
 * Display personality archetype
 */
function displayPersonality(personality) {
    document.getElementById('personalityEmoji').textContent = personality.emoji;
    document.getElementById('personalityName').textContent = personality.name;
    document.getElementById('personalityTitle').textContent = personality.title;
    document.getElementById('personalityDesc').textContent = personality.description;

    // Display characteristics
    const container = document.getElementById('personalityCharacteristics');
    container.innerHTML = personality.characteristics
        .map(char => `<div class="characteristic-tag">${char}</div>`)
        .join('');
}

/**
 * Display core metrics
 */
function displayMetrics(metrics) {
    // Total tweets
    animateNumber('totalTweets', metrics.total_tweets);

    // Total engagement
    animateNumber('totalEngagement', metrics.engagement.total_engagement);

    // Engagement efficiency
    document.getElementById('engagementEfficiency').textContent =
        `${metrics.engagement_efficiency}:1`;
}

/**
 * Display network metrics
 */
function displayNetwork(network) {
    // Twitter Bestie
    if (network.twitter_bestie) {
        document.getElementById('twitterBestie').textContent =
            `@${network.twitter_bestie.username}`;
        document.getElementById('bestieDesc').textContent =
            network.twitter_bestie.description;
    } else {
        document.getElementById('twitterBestie').textContent = '-';
    }
}

/**
 * Display content analysis
 */
function displayContent(content) {
    // Word cloud
    const wordCloud = document.getElementById('wordCloud');
    wordCloud.innerHTML = content.word_cloud
        .map(item => {
            const size = Math.min(16 + (item.frequency / 2), 32);
            return `<div class="word-item" style="font-size: ${size}px">${item.word}</div>`;
        })
        .join('');

    // Top emojis
    const emojiList = document.getElementById('topEmojis');
    if (content.top_emojis.length > 0) {
        emojiList.innerHTML = content.top_emojis
            .map(item => `
                <div class="emoji-item">
                    <span class="emoji">${item.emoji}</span>
                    <span class="count">${item.count}x</span>
                </div>
            `)
            .join('');
    } else {
        emojiList.innerHTML = '<p style="color: var(--color-text-muted)">Emoji kullanımı bulunamadı</p>';
    }

    // Top hashtags
    const hashtagList = document.getElementById('topHashtags');
    if (content.top_hashtags.length > 0) {
        hashtagList.innerHTML = content.top_hashtags
            .map(item => `
                <div class="hashtag-item">
                    <span class="hashtag-tag">${item.hashtag}</span>
                    <span class="hashtag-category">${item.category}</span>
                </div>
            `)
            .join('');
    } else {
        hashtagList.innerHTML = '<p style="color: var(--color-text-muted)">Hashtag kullanımı bulunamadı</p>';
    }
}

/**
 * Display timing analysis
 */
function displayTiming(timing) {
    // Peak hour
    const hourly = timing.hourly_activity;
    document.getElementById('peakHour').textContent =
        `${String(hourly.peak_hour).padStart(2, '0')}:00`;
    document.getElementById('peakHourLabel').textContent = hourly.label;

    // Most active day
    document.getElementById('mostActiveDay').textContent =
        timing.most_active_day.day;

    // Create charts
    createHourlyChart(hourly);
    createWeeklyChart(timing.most_active_day);
}

/**
 * Create hourly activity chart
 */
function createHourlyChart(hourlyData) {
    const ctx = document.getElementById('hourlyChart').getContext('2d');

    new Chart(ctx, {
        type: 'radar',
        data: {
            labels: Array.from({ length: 24 }, (_, i) => `${i}:00`),
            datasets: [{
                label: 'Aktivite %',
                data: hourlyData.distribution,
                fill: true,
                backgroundColor: 'rgba(0, 242, 254, 0.2)',
                borderColor: 'rgba(0, 242, 254, 1)',
                pointBackgroundColor: 'rgba(0, 242, 254, 1)',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: 'rgba(0, 242, 254, 1)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                r: {
                    beginAtZero: true,
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.6)'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    pointLabels: {
                        color: 'rgba(255, 255, 255, 0.8)',
                        font: {
                            size: 11
                        }
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

/**
 * Create weekly activity chart
 */
function createWeeklyChart(weeklyData) {
    const ctx = document.getElementById('weeklyChart').getContext('2d');

    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: weeklyData.day_names,
            datasets: [{
                label: 'Tweet Sayısı',
                data: weeklyData.distribution,
                backgroundColor: 'rgba(102, 126, 234, 0.6)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.6)'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                },
                x: {
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.8)'
                    },
                    grid: {
                        display: false
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                }
            }
        }
    });
}

/**
 * Display special moments
 */
function displaySpecialMoments(data) {
    const container = document.getElementById('specialMomentsContent');
    const moments = [];

    // Ratio tweet
    if (data.metrics.ratio_tweet) {
        const ratio = data.metrics.ratio_tweet;
        moments.push(`
            <div class="moment-card">
                <h3>😱 Ratio Yediğiniz An</h3>
                <p><strong>Tweet:</strong> "${ratio.text}"</p>
                <p><strong>Oran:</strong> ${ratio.replies} yanıt / ${ratio.likes} beğeni (${ratio.ratio}:1)</p>
            </div>
        `);
    }

    // Tweet marathons
    if (data.timing.tweet_marathons && data.timing.tweet_marathons.length > 0) {
        data.timing.tweet_marathons.forEach(marathon => {
            moments.push(`
                <div class="moment-card">
                    <h3>🏃 Tweet Maratonu</h3>
                    <p><strong>Tarih:</strong> ${marathon.date}</p>
                    <p><strong>Saat:</strong> ${marathon.time}</p>
                    <p><strong>Tweet Sayısı:</strong> 1 saat içinde ${marathon.count} tweet!</p>
                </div>
            `);
        });
    }

    // Sentiment
    if (data.content.sentiment.most_positive) {
        moments.push(`
            <div class="moment-card">
                <h3>😊 En Pozitif Tweetiniz</h3>
                <p>"${data.content.sentiment.most_positive.text}"</p>
            </div>
        `);
    }

    if (data.content.sentiment.most_negative) {
        moments.push(`
            <div class="moment-card">
                <h3>😤 En Negatif Tweetiniz</h3>
                <p>"${data.content.sentiment.most_negative.text}"</p>
            </div>
        `);
    }

    // Platonic interaction
    if (data.network.platonic_interaction) {
        const platonic = data.network.platonic_interaction;
        moments.push(`
            <div class="moment-card">
                <h3>💔 Platonik Etkileşim</h3>
                <p><strong>@${platonic.username}</strong> hesabına ${platonic.reply_count} yanıt attınız ama karşılık alamadınız!</p>
            </div>
        `);
    }

    container.innerHTML = moments.length > 0
        ? moments.join('')
        : '<p style="text-align: center; color: var(--color-text-muted)">Özel bir an bulunamadı</p>';
}

/**
 * Animate number counting
 */
function animateNumber(elementId, target) {
    const element = document.getElementById(elementId);
    const duration = 1000;
    const steps = 60;
    const increment = target / steps;
    let current = 0;

    const timer = setInterval(() => {
        current += increment;
        if (current >= target) {
            element.textContent = formatNumber(target);
            clearInterval(timer);
        } else {
            element.textContent = formatNumber(Math.floor(current));
        }
    }, duration / steps);
}

/**
 * Format number with thousands separator
 */
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}

/**
 * Show specific section
 */
function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(sectionId).classList.add('active');
}

/**
 * Show guide modal
 */
function showGuide() {
    document.getElementById('guideModal').classList.add('active');
}

/**
 * Close guide modal
 */
function closeGuide() {
    document.getElementById('guideModal').classList.remove('active');
}

/**
 * Share results
 */
function shareResults() {
    if (!analysisResults) return;

    const text = `Twitter Wrapped 2025 🎉\n\n` +
        `Kişiliğim: ${analysisResults.personality.name}\n` +
        `Toplam Tweet: ${analysisResults.metrics.total_tweets}\n` +
        `Toplam Etkileşim: ${formatNumber(analysisResults.metrics.engagement.total_engagement)}\n\n` +
        `#TwitterWrapped #TwitterWrapped2025`;

    // Try to use Web Share API
    if (navigator.share) {
        navigator.share({
            title: 'Twitter Wrapped 2025',
            text: text
        }).catch(err => console.log('Share cancelled'));
    } else {
        // Fallback: copy to clipboard
        navigator.clipboard.writeText(text).then(() => {
            alert('Sonuçlarınız panoya kopyalandı! 📋');
        });
    }
}

/**
 * Restart analysis
 */
function restart() {
    analysisResults = null;
    showSection('landing');

    // Reset file input
    document.getElementById('fileInput').value = '';

    // Reset progress
    updateProcessingStatus('ZIP dosyası açılıyor...', 0);
}

// Close modal on outside click
document.addEventListener('click', (e) => {
    const modal = document.getElementById('guideModal');
    if (e.target === modal) {
        closeGuide();
    }
});

// Override share action: render results section to image and open Twitter intent
async function shareResults() {
    if (!analysisResults) return;

    const resultsSection = document.getElementById('results');
    const shareStatus = document.getElementById('shareStatus');
    if (shareStatus) {
        shareStatus.textContent = 'Görsel hazırlanıyor...';
    }

    try {
        const canvas = await html2canvas(resultsSection, {
            backgroundColor: '#0b1021',
            scale: 2,
            useCORS: true,
            windowWidth: resultsSection.scrollWidth,
            windowHeight: resultsSection.scrollHeight
        });

        const dataUrl = canvas.toDataURL('image/png');

        // Görseli indir
        const link = document.createElement('a');
        link.href = dataUrl;
        link.download = 'twitter-wrapped.png';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        const text = `Twitter Wrapped 2025 ✅\n\n` +
            `Kişilik: ${analysisResults.personality.name}\n` +
            `Toplam Tweet: ${analysisResults.metrics.total_tweets}\n` +
            `Toplam Etkileşim: ${formatNumber(analysisResults.metrics.engagement.total_engagement)}\n\n` +
            `Görsel indirildi; tweet atarken görseli ekle.\n` +
            `#TwitterWrapped #TwitterWrapped2025`;

        // Twitter intent link aç
        const intentUrl = `https://twitter.com/intent/tweet?text=${encodeURIComponent(text)}`;
        window.open(intentUrl, '_blank');

        if (shareStatus) {
            shareStatus.textContent = 'Görsel indirildi. Açılan Twitter sekmesinde görseli ekleyip paylaşabilirsin.';
        }
    } catch (error) {
        console.error('Share error:', error);
        alert('Paylaşım görseli oluşturulamadı. Lütfen tekrar deneyin.');
        if (shareStatus) {
            shareStatus.textContent = '';
        }
    }
}
