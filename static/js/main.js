// Global functions and utilities
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

function showToast(message, type = 'info') {
    console.log(`${type}: ${message}`);
}
