/**
 * Taxi Business Manager - Frontend JavaScript
 * =============================================
 * 
 * This file handles all the interactive functionality:
 * - Fetching and displaying trips from the API
 * - Adding new trips
 * - Editing existing trips
 * - Deleting trips
 * - Updating statistics
 * 
 * For beginners:
 * - API calls use the 'fetch' function to communicate with the backend
 * - We use async/await syntax for cleaner asynchronous code
 */

// ============================================
// Configuration
// ============================================

// Dynamically determine API URL
// If running on localhost, use backend port 8000
// If running in production (Vercel), use relative path /api
const isLocal = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1';
const API_BASE_URL = isLocal ? 'http://localhost:8000/api' : '/api';

// ============================================
// DOM Elements
// ============================================

// Stats elements
const totalTripsEl = document.getElementById('total-trips');
const totalRevenueEl = document.getElementById('total-revenue');
const totalFuelEl = document.getElementById('total-fuel');
const totalProfitEl = document.getElementById('total-profit');

// Form elements
const tripForm = document.getElementById('trip-form');
const submitBtn = document.getElementById('submit-btn');
const distanceInput = document.getElementById('distance_km');
const costPerKmInput = document.getElementById('cost_per_km');
const fuelCostInput = document.getElementById('fuel_cost');
const previewTotal = document.getElementById('preview-total');
const previewProfit = document.getElementById('preview-profit');

// Table elements
const tripsTbody = document.getElementById('trips-tbody');
const emptyState = document.getElementById('empty-state');
const tripsTable = document.getElementById('trips-table');

// Modal elements
const editModal = document.getElementById('edit-modal');
const editForm = document.getElementById('edit-form');
const editTripId = document.getElementById('edit-trip-id');
const modalClose = document.getElementById('modal-close');
const btnCancel = document.getElementById('btn-cancel');

// Toast element
const toast = document.getElementById('toast');

// ============================================
// Utility Functions
// ============================================

/**
 * Format a number as Indian Rupee currency
 */
function formatCurrency(amount) {
    return '₹' + parseFloat(amount).toLocaleString('en-IN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

/**
 * Show a toast notification
 * @param {string} message - The message to display
 * @param {string} type - 'success', 'error', or 'info'
 */
function showToast(message, type = 'info') {
    const icons = {
        success: '✅',
        error: '❌',
        info: 'ℹ️'
    };

    toast.querySelector('.toast-icon').textContent = icons[type];
    toast.querySelector('.toast-message').textContent = message;
    toast.className = `toast ${type} show`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

/**
 * Update the calculation preview as user types
 */
function updateCalculationPreview() {
    const distance = parseFloat(distanceInput.value) || 0;
    const costPerKm = parseFloat(costPerKmInput.value) || 0;
    const fuelCost = parseFloat(fuelCostInput.value) || 0;

    const totalCost = distance * costPerKm;
    const profit = totalCost - fuelCost;

    previewTotal.textContent = formatCurrency(totalCost);
    previewProfit.textContent = formatCurrency(profit);

    // Update profit color based on positive/negative
    previewProfit.className = profit >= 0 ? 'calc-value profit-positive' : 'calc-value profit-negative';
}

// ============================================
// API Functions
// ============================================

/**
 * Fetch all trips from the backend
 */
async function fetchTrips() {
    try {
        const response = await fetch(`${API_BASE_URL}/trips`);
        if (!response.ok) throw new Error('Failed to fetch trips');
        return await response.json();
    } catch (error) {
        console.error('Error fetching trips:', error);
        showToast('Failed to load trips. Is the backend running?', 'error');
        return [];
    }
}

/**
 * Fetch statistics from the backend
 */
async function fetchStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/stats`);
        if (!response.ok) throw new Error('Failed to fetch stats');
        return await response.json();
    } catch (error) {
        console.error('Error fetching stats:', error);
        return null;
    }
}

/**
 * Create a new trip
 */
async function createTrip(tripData) {
    try {
        const response = await fetch(`${API_BASE_URL}/trips`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(tripData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to create trip');
        }

        return await response.json();
    } catch (error) {
        console.error('Error creating trip:', error);
        throw error;
    }
}

/**
 * Update an existing trip
 */
async function updateTrip(tripId, tripData) {
    try {
        const response = await fetch(`${API_BASE_URL}/trips/${tripId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(tripData)
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to update trip');
        }

        return await response.json();
    } catch (error) {
        console.error('Error updating trip:', error);
        throw error;
    }
}

/**
 * Delete a trip
 */
async function deleteTrip(tripId) {
    try {
        const response = await fetch(`${API_BASE_URL}/trips/${tripId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Failed to delete trip');
        }

        return true;
    } catch (error) {
        console.error('Error deleting trip:', error);
        throw error;
    }
}

// ============================================
// UI Update Functions
// ============================================

/**
 * Update the statistics display
 */
async function updateStats() {
    const stats = await fetchStats();
    if (stats) {
        totalTripsEl.textContent = stats.total_trips;
        totalRevenueEl.textContent = formatCurrency(stats.total_revenue);
        totalFuelEl.textContent = formatCurrency(stats.total_fuel_cost);
        totalProfitEl.textContent = formatCurrency(stats.total_profit);
    }
}

/**
 * Render a single trip row in the table
 */
function createTripRow(trip) {
    const profit = parseFloat(trip.profit);
    const profitClass = profit >= 0 ? 'positive' : 'negative';

    const row = document.createElement('tr');
    row.innerHTML = `
        <td>${escapeHtml(trip.customer_name)}</td>
        <td>
            <div class="route-cell">
                <span class="route-from">📍 ${escapeHtml(trip.pickup_location)}</span>
                <span class="route-to">🏁 ${escapeHtml(trip.drop_location)}</span>
            </div>
        </td>
        <td>${parseFloat(trip.distance_km).toFixed(1)} km</td>
        <td>${formatCurrency(trip.cost_per_km)}</td>
        <td>${formatCurrency(trip.total_cost)}</td>
        <td>${formatCurrency(trip.fuel_cost)}</td>
        <td class="profit-cell ${profitClass}">${formatCurrency(profit)}</td>
        <td>
            <div class="action-buttons">
                <button class="btn-action btn-edit" onclick="openEditModal(${trip.id})" title="Edit">
                    ✏️
                </button>
                <button class="btn-action btn-delete" onclick="confirmDelete(${trip.id})" title="Delete">
                    🗑️
                </button>
            </div>
        </td>
    `;
    return row;
}

/**
 * Escape HTML to prevent XSS attacks
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Render all trips in the table
 */
async function renderTrips() {
    const trips = await fetchTrips();

    // Clear existing rows
    tripsTbody.innerHTML = '';

    if (trips.length === 0) {
        tripsTable.style.display = 'none';
        emptyState.classList.add('show');
    } else {
        tripsTable.style.display = 'table';
        emptyState.classList.remove('show');

        trips.forEach(trip => {
            tripsTbody.appendChild(createTripRow(trip));
        });
    }

    // Update stats
    await updateStats();
}

// ============================================
// Event Handlers
// ============================================

// Listen for form input changes to update preview
distanceInput.addEventListener('input', updateCalculationPreview);
costPerKmInput.addEventListener('input', updateCalculationPreview);
fuelCostInput.addEventListener('input', updateCalculationPreview);

// Handle form submission
tripForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    // Get form data
    const formData = new FormData(tripForm);
    const tripData = {
        customer_name: formData.get('customer_name'),
        pickup_location: formData.get('pickup_location'),
        drop_location: formData.get('drop_location'),
        distance_km: parseFloat(formData.get('distance_km')),
        cost_per_km: parseFloat(formData.get('cost_per_km')),
        fuel_cost: parseFloat(formData.get('fuel_cost'))
    };

    // Disable submit button
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="loading"></span> Adding...';

    try {
        await createTrip(tripData);
        showToast('Trip added successfully!', 'success');
        tripForm.reset();
        // Reset cost_per_km to default
        costPerKmInput.value = '15';
        updateCalculationPreview();
        await renderTrips();
    } catch (error) {
        showToast(error.message, 'error');
    } finally {
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<span class="btn-icon">➕</span><span class="btn-text">Add Trip</span>';
    }
});

// Store trips data for editing
let tripsData = [];

/**
 * Open the edit modal for a specific trip
 */
async function openEditModal(tripId) {
    try {
        const response = await fetch(`${API_BASE_URL}/trips/${tripId}`);
        if (!response.ok) throw new Error('Trip not found');

        const trip = await response.json();

        // Populate form fields
        editTripId.value = trip.id;
        document.getElementById('edit_customer_name').value = trip.customer_name;
        document.getElementById('edit_pickup_location').value = trip.pickup_location;
        document.getElementById('edit_drop_location').value = trip.drop_location;
        document.getElementById('edit_distance_km').value = trip.distance_km;
        document.getElementById('edit_cost_per_km').value = trip.cost_per_km;
        document.getElementById('edit_fuel_cost').value = trip.fuel_cost;

        // Show modal
        editModal.classList.add('show');
    } catch (error) {
        showToast('Failed to load trip details', 'error');
    }
}

// Make openEditModal available globally
window.openEditModal = openEditModal;

/**
 * Close the edit modal
 */
function closeEditModal() {
    editModal.classList.remove('show');
    editForm.reset();
}

// Modal close handlers
modalClose.addEventListener('click', closeEditModal);
btnCancel.addEventListener('click', closeEditModal);
editModal.addEventListener('click', (e) => {
    if (e.target === editModal) closeEditModal();
});

// Handle edit form submission
editForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const tripId = editTripId.value;
    const tripData = {
        customer_name: document.getElementById('edit_customer_name').value,
        pickup_location: document.getElementById('edit_pickup_location').value,
        drop_location: document.getElementById('edit_drop_location').value,
        distance_km: parseFloat(document.getElementById('edit_distance_km').value),
        cost_per_km: parseFloat(document.getElementById('edit_cost_per_km').value),
        fuel_cost: parseFloat(document.getElementById('edit_fuel_cost').value)
    };

    try {
        await updateTrip(tripId, tripData);
        showToast('Trip updated successfully!', 'success');
        closeEditModal();
        await renderTrips();
    } catch (error) {
        showToast(error.message, 'error');
    }
});

/**
 * Confirm and delete a trip
 */
async function confirmDelete(tripId) {
    if (confirm('Are you sure you want to delete this trip? This action cannot be undone.')) {
        try {
            await deleteTrip(tripId);
            showToast('Trip deleted successfully!', 'success');
            await renderTrips();
        } catch (error) {
            showToast(error.message, 'error');
        }
    }
}

// Make confirmDelete available globally
window.confirmDelete = confirmDelete;

// ============================================
// Initialize App
// ============================================

/**
 * Initialize the application
 */
async function init() {
    console.log('🚕 NAMMA TAXI initialized');

    // Initial render
    await renderTrips();

    // Update calculation preview with default values
    updateCalculationPreview();
}

// Start the app when DOM is loaded
document.addEventListener('DOMContentLoaded', init);
