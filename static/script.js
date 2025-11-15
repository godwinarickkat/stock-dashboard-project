// Configuration
// We use a relative path so it works on any server
const API_BASE_URL = '/api';

// DOM Elements
const companyListEl = document.getElementById('company-list');
const chartTitleEl = document.getElementById('chart-title');
const summaryHighEl = document.getElementById('summary-high');
const summaryLowEl = document.getElementById('summary-low');
const summaryAvgEl = document.getElementById('summary-avg');

// Comparison Elements
const compareSymbol1El = document.getElementById('compare-symbol1');
const compareSymbol2El = document.getElementById('compare-symbol2');
const compareBtn = document.getElementById('compare-btn');
const compareChartContainer = document.getElementById('compare-chart-container');

// Chart.js Instances
let stockChart; // This will hold the main chart instance
let compareChart; // This will hold the comparison chart instance

// Set global Chart.js defaults for dark mode
Chart.defaults.color = '#c9d1d9'; // Light grey text
Chart.defaults.borderColor = '#30363d'; // Lighter grid lines

/**
 * Initializes the main Chart.js chart
 */
function createMainChart() {
    const ctx = document.getElementById('stockChart').getContext('2d');
    stockChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Close Price',
                    data: [],
                    borderColor: 'rgba(0, 123, 255, 1)',
                    backgroundColor: 'rgba(0, 123, 255, 0.1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: true
                },
                {
                    label: '7-day MA',
                    data: [],
                    borderColor: 'rgba(255, 99, 132, 1)',
                    borderWidth: 2,
                    borderDash: [5, 5], // Dotted line
                    tension: 0.1,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    title: { display: true, text: 'Date' },
                    grid: {
                        color: '#30363d' // Lighter grid lines
                    }
                },
                y: {
                    title: { display: true, text: 'Price' },
                    grid: {
                        color: '#30363d' // Lighter grid lines
                    }
                }
            },
            plugins: {
                legend: {
                    labels: {
                        color: '#e1e1e1' // Legend text color
                    }
                }
            }
        }
    });
}

/**
 * Initializes the comparison Chart.js chart
 */
function createCompareChart() {
    const ctx = document.getElementById('compareChart').getContext('2d');
    compareChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Stock 1 Close',
                    data: [],
                    borderColor: 'rgba(0, 123, 255, 1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: false
                },
                {
                    label: 'Stock 2 Close',
                    data: [],
                    borderColor: 'rgba(40, 167, 69, 1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    title: { display: true, text: 'Date' },
                    grid: {
                        color: '#30363d' // Lighter grid lines
                    }
                },
                y: {
                    title: { display: true, text: 'Price' },
                    grid: {
                        color: '#30363d' // Lighter grid lines
                    }
                }
            },
            plugins: {
                legend: {
                    labels: {
                        color: '#e1e1e1' // Legend text color
                    }
                },
                tooltip: {
                    mode: 'index', // Show both tooltips on hover
                    intersect: false
                }
            }
        }
    });
}

// (The rest of your script.js file remains the same)
// async function loadCompanyList() ...

/**
 * Initializes the comparison Chart.js chart
 */
function createCompareChart() {
    const ctx = document.getElementById('compareChart').getContext('2d');
    compareChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Stock 1 Close',
                    data: [],
                    borderColor: 'rgba(0, 123, 255, 1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: false
                },
                {
                    label: 'Stock 2 Close',
                    data: [],
                    borderColor: 'rgba(40, 167, 69, 1)',
                    borderWidth: 2,
                    tension: 0.1,
                    fill: false
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                x: {
                    title: { display: true, text: 'Date' }
                },
                y: {
                    title: { display: true, text: 'Price' }
                }
            },
            plugins: {
                tooltip: {
                    mode: 'index', // Show both tooltips on hover
                    intersect: false
                }
            }
        }
    });
}


/**
 * Fetches the list of companies and populates the sidebar
 */
async function loadCompanyList() {
    try {
        const response = await fetch(`${API_BASE_URL}/companies`);
        const data = await response.json();
        
        companyListEl.innerHTML = ''; // Clear existing list
        
        data.companies.forEach((symbol, index) => {
            // Populate sidebar list
            const link = document.createElement('a');
            link.href = '#';
            link.textContent = symbol;
            link.dataset.symbol = symbol; // Store symbol in data attribute
            link.onclick = (e) => {
                e.preventDefault();
                // Remove 'active' class from all links
                document.querySelectorAll('#company-list a').forEach(a => a.classList.remove('active'));
                // Add 'active' class to the clicked link
                link.classList.add('active');
                
                // Load data for this symbol
                loadStockData(symbol);
                loadStockSummary(symbol);
            };
            companyListEl.appendChild(link);

            // Populate compare dropdowns
            const option1 = new Option(symbol, symbol);
            const option2 = new Option(symbol, symbol);
            compareSymbol1El.add(option1);
            compareSymbol2El.add(option2);
        });

        // Set default comparison symbols
        if (data.companies.length >= 2) {
            compareSymbol1El.value = data.companies[0];
            compareSymbol2El.value = data.companies[1];
        }

    } catch (error) {
        console.error("Error loading company list:", error);
        companyListEl.innerHTML = "Failed to load companies.";
    }
}

/**
 * Fetches and displays stock data for a given symbol
 */
async function loadStockData(symbol) {
    if (!symbol) return;

    chartTitleEl.textContent = `Loading ${symbol}...`;
    try {
        // Fetch chart data (last 30 days by default)
        const response = await fetch(`${API_BASE_URL}/data/${symbol}?days=30`);
        const data = await response.json();

        // Update Chart
        const labels = data.map(d => new Date(d.date).toLocaleDateString());
        const closePrices = data.map(d => d.close);
        const movingAverages = data.map(d => d['7_day_ma']);

        stockChart.data.labels = labels;
        stockChart.data.datasets[0].data = closePrices;
        stockChart.data.datasets[1].data = movingAverages;
        stockChart.update();

        // Update Title
        chartTitleEl.textContent = `${symbol} - Last 30 Days`;

    } catch (error)
 {
        console.error("Error loading stock data:", error);
        chartTitleEl.textContent = `Failed to load data for ${symbol}`;
    }
}

/**
 * Fetches and displays stock summary data
 */
/**
 * Fetches and displays stock summary data
 */
async function loadStockSummary(symbol) {
    if (!symbol) return;

    // Reset summary while loading
    summaryHighEl.textContent = '...';
    summaryLowEl.textContent = '...';
    summaryAvgEl.textContent = '...';

    try {
        const response = await fetch(`${API_BASE_URL}/summary/${symbol}`);
        if (!response.ok) {
            throw new Error(`Failed to fetch summary: ${response.statusText}`);
        }
        const data = await response.json();

        // --- THIS IS THE FIX ---
        // We check for `null` or `undefined` specifically,
        // so that a value of 0.00 will still display correctly.
        
        summaryHighEl.textContent = (data['52_week_high'] != null)
            ? data['52_week_high'].toFixed(2)
            : 'N/A';
            
        summaryLowEl.textContent = (data['52_week_low'] != null)
            ? data['52_week_low'].toFixed(2)
            : 'N/A';
            
        summaryAvgEl.textContent = (data['52_week_avg_close'] != null)
            ? data['52_week_avg_close'].toFixed(2)
            : 'N/A';
        
    } catch (error) {
        console.error("Error loading stock summary:", error);
        summaryHighEl.textContent = 'Error';
        summaryLowEl.textContent = 'Error';
        summaryAvgEl.textContent = 'Error';
    }
}

/**
 * Fetches and displays comparison chart data
 */
async function loadCompareData() {
    const symbol1 = compareSymbol1El.value;
    const symbol2 = compareSymbol2El.value;

    if (symbol1 === symbol2) {
        alert("Please select two different stocks to compare.");
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/compare?symbol1=${symbol1}&symbol2=${symbol2}`);
        const data = await response.json();

        const labels = data.map(d => new Date(d.date).toLocaleDateString());
        const prices1 = data.map(d => d[symbol1]);
        const prices2 = data.map(d => d[symbol2]);

        compareChart.data.labels = labels;
        compareChart.data.datasets[0].data = prices1;
        compareChart.data.datasets[0].label = `${symbol1} Close`;
        compareChart.data.datasets[1].data = prices2;
        compareChart.data.datasets[1].label = `${symbol2} Close`;
        compareChart.update();

        compareChartContainer.style.display = 'block';

    } catch (error) {
        console.error("Error loading comparison data:", error);
    }
}


/**
 * Initialize the dashboard
 */
function init() {
    createMainChart();
    createCompareChart();
    loadCompanyList();

    // Add event listener for the compare button
    compareBtn.addEventListener('click', loadCompareData);
}

// Run the app
document.addEventListener('DOMContentLoaded', init);