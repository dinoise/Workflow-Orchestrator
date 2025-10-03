// State management
let currentPage = 1;
const perPage = 10;

// Dark mode toggle
const themeToggleBtn = document.getElementById('theme-toggle');
const themeToggleDarkIcon = document.getElementById('theme-toggle-dark-icon');
const themeToggleLightIcon = document.getElementById('theme-toggle-light-icon');

// Check for saved theme preference or default to dark mode
if (localStorage.getItem('color-theme') === 'light' || (!localStorage.getItem('color-theme') && window.matchMedia('(prefers-color-scheme: light)').matches)) {
    document.documentElement.classList.remove('dark');
    themeToggleLightIcon.classList.add('hidden');
    themeToggleDarkIcon.classList.remove('hidden');
} else {
    document.documentElement.classList.add('dark');
    themeToggleDarkIcon.classList.add('hidden');
    themeToggleLightIcon.classList.remove('hidden');
}

themeToggleBtn.addEventListener('click', function() {
    // Toggle icons
    themeToggleDarkIcon.classList.toggle('hidden');
    themeToggleLightIcon.classList.toggle('hidden');

    // Toggle dark mode
    if (document.documentElement.classList.contains('dark')) {
        document.documentElement.classList.remove('dark');
        localStorage.setItem('color-theme', 'light');
    } else {
        document.documentElement.classList.add('dark');
        localStorage.setItem('color-theme', 'dark');
    }
});

// DOM elements
const loading = document.getElementById('loading');
const error = document.getElementById('error');
const errorMessage = document.getElementById('error-message');
const executionsContainer = document.getElementById('executions-container');
const executionsList = document.getElementById('executions-list');

// Pagination elements
const prevMobile = document.getElementById('prev-mobile');
const nextMobile = document.getElementById('next-mobile');
const prevDesktop = document.getElementById('prev-desktop');
const nextDesktop = document.getElementById('next-desktop');
const showingFrom = document.getElementById('showing-from');
const showingTo = document.getElementById('showing-to');
const totalItems = document.getElementById('total-items');
const currentPageSpan = document.getElementById('current-page');
const totalPagesSpan = document.getElementById('total-pages');

// Status badge colors
const statusColors = {
    'pending': 'bg-gray-100 text-gray-800',
    'queued': 'bg-blue-100 text-blue-800',
    'running': 'bg-yellow-100 text-yellow-800',
    'completed': 'bg-green-100 text-green-800',
    'failed': 'bg-red-100 text-red-800',
    'cancelled': 'bg-gray-100 text-gray-800',
    'timeout': 'bg-orange-100 text-orange-800',
    'paused': 'bg-purple-100 text-purple-800'
};

// Fetch executions from API
async function fetchExecutions(page = 1) {
    try {
        showLoading();
        hideError();

        const response = await fetch(`/api/workflow-executions?page=${page}&per_page=${perPage}`);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();

        console.log( data )
        currentPage = data.current_page;

        renderExecutions(data.items);
        updatePagination(data);

        showExecutions();
    } catch (err) {
        showError(err.message);
    }
}

// Render executions list
function renderExecutions(executions) {
    executionsList.innerHTML = '';

    if (executions.length === 0) {
        executionsList.innerHTML = `
            <li class="px-6 py-12 text-center">
                <p class="text-gray-500 dark:text-gray-400">No se encontraron ejecuciones</p>
            </li>
        `;
        return;
    }

    // Mapeo de estados inglés -> español
    const statusTranslations = {
        'failed': 'Fallido',
        'completed': 'Completado',
        'running': 'En ejecución'
    };

    executions.forEach(execution => {
        const li = document.createElement('li');
        li.className = 'hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer transition-colors';
        li.onclick = () => goToDetail(execution.id);

        const statusColor = statusColors[execution.execution_status] || 'bg-gray-100 text-gray-800';
        const progressPercentage = execution.progress_percentage || 0;
        const createdDate = new Date(execution.started_at).toLocaleString('es-MX', { timeZone: 'America/Mexico_City' });
        
        // Traducir el estado
        const translatedStatus = statusTranslations[execution.execution_status] || execution.execution_status;

        li.innerHTML = `
            <div class="px-6 py-4">
                <div class="flex items-center justify-between">
                    <div class="flex-1 min-w-0">
                        <div class="flex items-center space-x-3">
                            <p class="text-sm font-medium text-gray-900 dark:text-white">
                                ${execution.external_reference_id ? `ID Oferta: ${execution.external_reference_id}` : `Ejecución #${execution.id}`}
                            </p>
                            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${statusColor}">
                                ${translatedStatus}
                            </span>
                        </div>
                        <div class="mt-2 flex items-center text-sm text-gray-500 dark:text-gray-400">
                            <span>${createdDate}</span>
                        </div>
                        <div class="mt-2 flex items-center text-sm text-gray-500 dark:text-gray-400">
                            <span>Pasos: ${execution.completed_steps}/${execution.total_steps}</span>
                            ${execution.failed_steps > 0 ? `<span class="mx-2">•</span><span class="text-red-600 dark:text-red-400">Fallidos: ${execution.failed_steps}</span>` : ''}
                        </div>
                        <!-- Progress bar -->
                        <div class="mt-2 w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                            <div class="bg-blue-600 dark:bg-blue-500 h-2 rounded-full transition-all" style="width: ${progressPercentage}%"></div>
                        </div>
                    </div>
                    <div class="ml-5 flex-shrink-0">
                        <svg class="h-5 w-5 text-gray-400 dark:text-gray-500" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                            <path fill-rule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clip-rule="evenodd" />
                        </svg>
                    </div>
                </div>
            </div>
        `;

        executionsList.appendChild(li);
    });
}

// Update pagination controls
function updatePagination(data) {
    const from = (data.current_page - 1) * data.per_page + 1;
    const to = Math.min(data.current_page * data.per_page, data.total);

    showingFrom.textContent = from;
    showingTo.textContent = to;
    totalItems.textContent = data.total;
    currentPageSpan.textContent = data.current_page;
    totalPagesSpan.textContent = data.pages;

    // Enable/disable buttons
    const hasPrev = data.has_prev;
    const hasNext = data.has_next;

    prevMobile.disabled = !hasPrev;
    prevDesktop.disabled = !hasPrev;
    nextMobile.disabled = !hasNext;
    nextDesktop.disabled = !hasNext;
}

// Navigation functions
function goToDetail(executionId) {
    window.location.href = `/executions/${executionId}`;
}

function goToPrevPage() {
    if (currentPage > 1) {
        fetchExecutions(currentPage - 1);
    }
}

function goToNextPage() {
    fetchExecutions(currentPage + 1);
}

// UI state functions
function showLoading() {
    loading.classList.remove('hidden');
    executionsContainer.classList.add('hidden');
}

function showExecutions() {
    loading.classList.add('hidden');
    executionsContainer.classList.remove('hidden');
}

function showError(message) {
    loading.classList.add('hidden');
    error.classList.remove('hidden');
    errorMessage.textContent = message;
}

function hideError() {
    error.classList.add('hidden');
}

// Event listeners
prevMobile.addEventListener('click', goToPrevPage);
prevDesktop.addEventListener('click', goToPrevPage);
nextMobile.addEventListener('click', goToNextPage);
nextDesktop.addEventListener('click', goToNextPage);

// Initialize
fetchExecutions(1);
