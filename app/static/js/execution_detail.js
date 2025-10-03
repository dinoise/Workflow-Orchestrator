// Timezone configuration
const TIMEZONE = 'America/Mexico_City';
const LOCALE = 'es-MX';

// Dark mode toggle
const themeToggleBtn = document.getElementById('theme-toggle');
const themeToggleDarkIcon = document.getElementById('theme-toggle-dark-icon');
const themeToggleLightIcon = document.getElementById('theme-toggle-light-icon');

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
    themeToggleDarkIcon.classList.toggle('hidden');
    themeToggleLightIcon.classList.toggle('hidden');

    if (document.documentElement.classList.contains('dark')) {
        document.documentElement.classList.remove('dark');
        localStorage.setItem('color-theme', 'light');
    } else {
        document.documentElement.classList.add('dark');
        localStorage.setItem('color-theme', 'dark');
    }
});

// DOM Elements
const loading = document.getElementById('loading');
const error = document.getElementById('error');
const errorMessage = document.getElementById('error-message');
const content = document.getElementById('content');
const stepper = document.getElementById('stepper');
const stepDetails = document.getElementById('step-details');
const closeDetailsBtn = document.getElementById('close-details');

// Status colors
const statusColors = {
    'pending': 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300',
    'queued': 'bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400',
    'running': 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400',
    'success': 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400',
    'completed': 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400',
    'failed': 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400',
    'cancelled': 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300',
    'timeout': 'bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-400',
    'skipped': 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300',
    'paused': 'bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-400'
};

// Log level colors
const logLevelColors = {
    'debug': 'text-gray-600 dark:text-gray-400',
    'info': 'text-blue-600 dark:text-blue-400',
    'warning': 'text-yellow-600 dark:text-yellow-400',
    'error': 'text-red-600 dark:text-red-400',
    'critical': 'text-red-800 dark:text-red-300'
};

// Mapeo de estados inglés -> español
const statusTranslations = {
    'failed': 'Fallido',
    'completed': 'Completado',
    'running': 'En ejecución',
    'cancelled': 'Cancelado',
    'success': 'Éxito'
};

let executionData = null;
let currentStream = null;

// Fetch initial execution detail (complete data with images)
async function fetchInitialData() {
    try {
        console.log('=== FETCHING INITIAL DATA ===');
        showLoading();
        hideError();

        const response = await fetch(`/api/workflow-executions/${EXECUTION_ID}`, {
            method: 'GET',
            headers: {
                'Accept': 'application/json'
            }
        });

        console.log('Initial data response status:', response.status);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        console.log('Initial data received:', data);
        executionData = data;
        updateUI(data);
        showContent();

        // Start SSE stream for updates
        console.log('Starting SSE stream...');
        startSSEStream();

    } catch (error) {
        console.error('Error fetching initial data:', error);
        showError(error.message);
    }
}

// Start SSE stream for live updates (lightweight data only)
async function startSSEStream() {
    let reader = null;

    try {
        console.log('=== STARTING SSE STREAM ===');
        console.log('Stream URL:', `/api/workflow-executions/${EXECUTION_ID}/stream`);

        // Cancel existing stream if any
        if (currentStream && currentStream.cancel) {
            console.log('Cancelling existing stream...');
            await currentStream.cancel();
        }

        const response = await fetch(`/api/workflow-executions/${EXECUTION_ID}/stream`, {
            method: 'GET',
            headers: {
                'Accept': 'text/event-stream'
            }
        });

        console.log('SSE response status:', response.status);
        console.log('SSE response headers:', response.headers);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        reader = response.body.getReader();
        console.log('Reader created successfully');
        const decoder = new TextDecoder();
        currentStream = {
            cancel: async () => {
                try {
                    await reader.cancel();
                } catch (e) {
                    console.log('Stream already closed');
                }
            }
        };

        // Show live indicator
        const liveIndicator = document.getElementById('live-indicator');
        if (liveIndicator) {
            liveIndicator.classList.remove('hidden');
        }

        let buffer = '';
        let streamFinished = false;

        while (!streamFinished) {
            try {
                const { value, done } = await reader.read();

                if (done) {
                    console.log('Stream completed normally');
                    hideLiveIndicator();
                    break;
                }

                // Decode and add to buffer
                const chunk = decoder.decode(value, { stream: true });
                console.log('Received chunk:', chunk.substring(0, 100) + (chunk.length > 100 ? '...' : ''));
                buffer += chunk;

                // Process complete lines
                const lines = buffer.split('\n');

                // Keep last incomplete line in buffer
                buffer = lines.pop() || '';

                for (const line of lines) {
                    if (line.trim() === '') continue; // Empty line

                    if (!line.startsWith('data: ')) continue; // Validate SSE format

                    try {
                        const jsonStr = line.substring(6).trim();
                        const data = JSON.parse(jsonStr);

                        console.log('SSE data received:', data);

                        // Check if execution finished
                        if (data.status === 'finished') {
                            console.log('Execution finished');
                            // Merge with existing data to keep images
                            mergeExecutionData(data.data);
                            updateUIFromSSE(data.data);
                            hideLiveIndicator();
                            streamFinished = true;
                            break;
                        }

                        if (data.status === 'timeout') {
                            console.log('SSE timeout');
                            hideLiveIndicator();
                            streamFinished = true;
                            break;
                        }

                        if (data.error) {
                            console.error('SSE error:', data.error);
                            showError(data.error);
                            hideLiveIndicator();
                            streamFinished = true;
                            break;
                        }

                        // Normal update - merge with existing data
                        console.log('Normal update received');
                        mergeExecutionData(data);
                        updateUIFromSSE(data);

                    } catch (e) {
                        console.error('Error parsing SSE data:', e, 'Line:', line);
                    }
                }

                if (streamFinished) break;

            } catch (readError) {
                // Check if it's a cancellation or real error
                if (readError.name === 'AbortError' || readError.message.includes('cancel')) {
                    console.log('Stream was cancelled');
                    break;
                }
                throw readError; // Re-throw if it's a real error
            }
        }

        // Process any remaining data in buffer
        if (buffer.trim() !== '') {
            console.warn('Unprocessed buffer content:', buffer);
        }

    } catch (error) {
        // Only log and show error if it's not a cancellation
        if (error.name !== 'AbortError' && !error.message.includes('cancel')) {
            console.error('Stream error:', error);
            hideLiveIndicator();
            // Don't show error if initial data already loaded
            if (!executionData) {
                showError(error.message);
            }
        } else {
            console.log('Stream cancelled, ignoring error');
        }
    } finally {
        currentStream = null;
        if (reader) {
            try {
                await reader.cancel();
            } catch (e) {
                // Ignore errors on cleanup
            }
        }
    }
}

// Merge SSE data (without images) with existing full data
function mergeExecutionData(sseData) {
    if (!executionData) {
        executionData = sseData;
        return;
    }

    // Keep the original metadata with images
    const fullMetadata = executionData.execution.execution_metadata;

    // Update execution data
    executionData.execution = {
        ...sseData.execution,
        execution_metadata: fullMetadata // Keep full metadata with images
    };

    // Update steps
    executionData.steps = sseData.steps;
}

// Update UI with new data (initial load - includes images)
function updateUI(data) {
    console.log('Updating UI with data:', data); // Debug
    renderExecutionInfo(data.execution);
    renderStepper(data.steps);
    renderMetadataTables(data.execution.execution_metadata);

    // If there's a step selected, update it too
    const stepDetailsContent = document.getElementById('step-details-content');
    if (stepDetailsContent && !stepDetailsContent.classList.contains('hidden')) {
        const currentStepOrder = parseInt(document.getElementById('detail-step-order').textContent);
        const stepIndex = data.steps.findIndex(s => s.step_execution.step_order === currentStepOrder);
        if (stepIndex !== -1) {
            showStepDetails(stepIndex);
        }
    }
}

// Update UI from SSE data (excludes images, only status updates)
function updateUIFromSSE(data) {
    console.log('Updating UI from SSE:', data);

    // Update execution info (excluding images which were already loaded)
    renderExecutionInfoWithoutImages(data.execution);

    // Update stepper
    renderStepper(data.steps);

    // If there's a step selected, update it too
    const stepDetailsContent = document.getElementById('step-details-content');
    if (stepDetailsContent && !stepDetailsContent.classList.contains('hidden')) {
        const currentStepOrder = parseInt(document.getElementById('detail-step-order').textContent);
        const stepIndex = data.steps.findIndex(s => s.step_execution.step_order === currentStepOrder);
        if (stepIndex !== -1) {
            showStepDetails(stepIndex);
        }
    }
}

// Render execution info without updating images (for SSE updates)
function renderExecutionInfoWithoutImages(execution) {
    // Header
    document.getElementById('header-exec-id').textContent = execution.id;
    document.getElementById('header-exec-reference').textContent = execution.external_reference_id || 'N/A';

    const statusColor = statusColors[execution.execution_status] || 'bg-gray-100 text-gray-800';
    const headerStatusBadge = document.getElementById('header-exec-status');
    headerStatusBadge.className = `px-3 py-1 rounded-full text-sm font-medium ${statusColor}`;
    const translatedStatus = statusTranslations[execution.execution_status] || execution.execution_status;
    headerStatusBadge.textContent = translatedStatus;

    // Summary section
    document.getElementById('exec-workflow-id').textContent = execution.workflow_id;
    document.getElementById('exec-started').textContent = execution.started_at ? new Date(execution.started_at).toLocaleString(LOCALE, { timeZone: TIMEZONE }) : 'No iniciado';

    document.getElementById('exec-completed').textContent = execution.completed_steps || 0;
    document.getElementById('exec-failed').textContent = execution.failed_steps || 0;
    document.getElementById('exec-skipped').textContent = execution.skipped_steps || 0;

    // DON'T update INE images - they were already loaded initially
}

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (currentStream && currentStream.cancel) {
        currentStream.cancel();
    }
});

// Render execution info
function renderExecutionInfo(execution) {
    // Header
    document.getElementById('header-exec-id').textContent = execution.id;
    document.getElementById('header-exec-reference').textContent = execution.external_reference_id || 'N/A';

    const statusColor = statusColors[execution.execution_status] || 'bg-gray-100 text-gray-800';
    const headerStatusBadge = document.getElementById('header-exec-status');
    headerStatusBadge.className = `px-3 py-1 rounded-full text-sm font-medium ${statusColor}`;
    const translatedStatus = statusTranslations[execution.execution_status] || execution.execution_status;
    headerStatusBadge.textContent = translatedStatus;

    // Summary section
    document.getElementById('exec-workflow-id').textContent = execution.workflow_id;
    document.getElementById('exec-started').textContent = execution.started_at ? new Date(execution.started_at).toLocaleString(LOCALE, { timeZone: TIMEZONE }) : 'No iniciado';

    document.getElementById('exec-completed').textContent = execution.completed_steps || 0;
    document.getElementById('exec-failed').textContent = execution.failed_steps || 0;
    document.getElementById('exec-skipped').textContent = execution.skipped_steps || 0;

    // Render INE images
    renderIneImages(execution.execution_metadata);
}

// Render INE images from execution metadata
function renderIneImages(metadata) {
    const ineFrontImage = document.getElementById('ine-front-image');
    const ineFrontPlaceholder = document.getElementById('ine-front-placeholder');
    const ineBackImage = document.getElementById('ine-back-image');
    const ineBackPlaceholder = document.getElementById('ine-back-placeholder');

    // Check if state and images exist in metadata
    if (metadata && metadata.state) {
        // Front image
        if (metadata.state.ine_front_image) {
            ineFrontImage.src = `data:image/jpeg;base64,${metadata.state.ine_front_image}`;
            ineFrontImage.classList.remove('hidden');
            ineFrontPlaceholder.classList.add('hidden');
        }

        // Back image
        if (metadata.state.ine_back_image) {
            ineBackImage.src = `data:image/jpeg;base64,${metadata.state.ine_back_image}`;
            ineBackImage.classList.remove('hidden');
            ineBackPlaceholder.classList.add('hidden');
        }
    }
}

// Render metadata tables (now as accordion lists)
function renderMetadataTables(metadata) {
    if (!metadata || !metadata.state) return;

    const state = metadata.state;

    // Render Flow UUID and Selected Plazo
    if (state.flow_uuid) {
        document.getElementById('flow-uuid').textContent = state.flow_uuid;
    }
    if (state.selected_plazo) {
        document.getElementById('selected-plazo').textContent = state.selected_plazo;
    }

    // Render User Data
    if (state.user_data && Object.keys(state.user_data).length > 0) {
        const userDataList = document.getElementById('user-data-list');
        userDataList.innerHTML = '';

        Object.entries(state.user_data).forEach(([key, value]) => {
            if (value !== null && value !== '') {
                const item = document.createElement('div');
                item.className = 'flex justify-between py-1 border-b border-gray-100 dark:border-gray-700';
                item.innerHTML = `
                    <span class="text-gray-600 dark:text-gray-400">${formatFieldName(key)}:</span>
                    <span class="font-medium text-gray-900 dark:text-white">${value}</span>
                `;
                userDataList.appendChild(item);
            }
        });
    }

    // Render Form Data
    if (state.form_data && Object.keys(state.form_data).length > 0) {
        const formDataList = document.getElementById('form-data-list');
        formDataList.innerHTML = '';

        Object.entries(state.form_data).forEach(([key, value]) => {
            if (value !== null && value !== '') {
                const item = document.createElement('div');
                item.className = 'flex justify-between py-1 border-b border-gray-100 dark:border-gray-700';
                item.innerHTML = `
                    <span class="text-gray-600 dark:text-gray-400">${formatFieldName(key)}:</span>
                    <span class="font-medium text-gray-900 dark:text-white">${value}</span>
                `;
                formDataList.appendChild(item);
            }
        });
    }

    // Render Offers
    if (state.offers && state.offers.length > 0) {
        const offersList = document.getElementById('offers-list');
        offersList.innerHTML = '';

        state.offers.forEach((offer) => {
            const isSelected = state.selected_plazo && offer.plazo.toString() === state.selected_plazo.toString();

            const item = document.createElement('div');
            item.className = `p-3 rounded-lg border ${isSelected ? 'bg-green-50 dark:bg-green-900/20 border-green-500' : 'bg-gray-50 dark:bg-gray-900 border-gray-200 dark:border-gray-700'}`;
            item.innerHTML = `
                <div class="flex justify-between items-center mb-1">
                    <span class="font-bold text-gray-900 dark:text-white">${offer.plazo} semanas</span>
                    ${isSelected ? '<span class="text-xs bg-green-500 text-white px-2 py-0.5 rounded">Seleccionado</span>' : ''}
                </div>
                <div class="text-xs space-y-0.5">
                    <div class="flex justify-between">
                        <span class="text-gray-600 dark:text-gray-400">Pago:</span>
                        <span class="font-medium text-gray-900 dark:text-white">$${formatCurrency(offer.pago)}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-600 dark:text-gray-400">Enganche:</span>
                        <span class="font-medium text-gray-900 dark:text-white">$${formatCurrency(offer.enganche)}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-600 dark:text-gray-400">Financiado:</span>
                        <span class="font-medium text-gray-900 dark:text-white">$${formatCurrency(offer.monto_financiado)}</span>
                    </div>
                    <div class="flex justify-between">
                        <span class="text-gray-600 dark:text-gray-400">Tasa:</span>
                        <span class="font-medium text-gray-900 dark:text-white">${offer.tasa_interes ? offer.tasa_interes.toFixed(2) : '-'}%</span>
                    </div>
                </div>
            `;
            offersList.appendChild(item);
        });
    }
}

// Format field name from camelCase to Title Case
function formatFieldName(fieldName) {
    return fieldName
        .replace(/([A-Z])/g, ' $1')
        .replace(/^./, str => str.toUpperCase())
        .trim();
}

// Format currency
function formatCurrency(value) {
    if (value === null || value === undefined) return '-';
    return new Intl.NumberFormat('es-MX', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    }).format(value);
}

// Render stepper
function renderStepper(steps) {
    stepper.innerHTML = '';

    steps.forEach((stepData, index) => {
        const step = stepData.step_execution;
        const isLast = index === steps.length - 1;

        // Step status icon and color
        let stepIcon = '';
        let stepColor = 'text-gray-500 dark:text-gray-400';

        if (step.execution_status === 'success') {
            stepIcon = '<svg class="w-3.5 h-3.5" aria-hidden="true" fill="none" viewBox="0 0 16 12"><path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M1 5.917 5.724 10.5 15 1.5"/></svg>';
            stepColor = 'text-green-600 dark:text-green-500';
        } else if (step.execution_status === 'failed') {
            stepIcon = '<svg class="w-3.5 h-3.5" aria-hidden="true" fill="none" viewBox="0 0 14 14"><path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m1 1 6 6m0 0 6 6M7 7l6-6M7 7l-6 6"/></svg>';
            stepColor = 'text-red-600 dark:text-red-500';
        } else if (step.execution_status === 'running') {
            stepIcon = '<div class="w-2.5 h-2.5 bg-current rounded-full animate-pulse"></div>';
            stepColor = 'text-yellow-600 dark:text-yellow-500';
        } else if (step.execution_status === 'cancelled' || step.execution_status === 'skipped') {
            stepIcon = '<span class="text-xs">⊘</span>';
            stepColor = 'text-gray-400 dark:text-gray-600';
        } else {
            stepIcon = `<span class="text-xs">${step.step_order}</span>`;
        }

        const li = document.createElement('li');
        li.className = `flex items-center ${!isLast ? 'w-full' : ''} cursor-pointer hover:opacity-80 transition-opacity`;
        li.onclick = () => showStepDetails(index);

        li.innerHTML = `
            <div class="flex flex-col items-center ${stepColor}">
                <span class="flex items-center justify-center w-10 h-10 bg-gray-100 dark:bg-gray-700 rounded-full lg:h-12 lg:w-12 shrink-0">
                    ${stepIcon}
                </span>
                <span class="mt-2 text-xs font-medium text-center max-w-[80px] truncate" title="${step.step_name || `Paso ${step.step_order}`}">${step.step_name || `Paso ${step.step_order}`}</span>
            </div>
            ${!isLast ? `<div class="w-full bg-gray-200 dark:bg-gray-700 h-0.5 mx-4"></div>` : ''}
        `;

        stepper.appendChild(li);
    });
}

// Show step details
function showStepDetails(stepIndex) {
    const stepData = executionData.steps[stepIndex];
    const step = stepData.step_execution;

    // Hide empty state and show details
    document.getElementById('no-step-selected').classList.add('hidden');
    document.getElementById('step-details-content').classList.remove('hidden');

    document.getElementById('detail-step-order').textContent = step.step_order;
    document.getElementById('detail-step-name').textContent = step.step_name;

    const statusColor = statusColors[step.execution_status] || 'bg-gray-100 text-gray-800';
    const statusBadge = document.getElementById('detail-status');
    statusBadge.className = `inline-block px-2 py-1 rounded text-xs font-medium ${statusColor}`;

    const translatedStatus = statusTranslations[step.execution_status] || step.execution_status;
    statusBadge.textContent = translatedStatus;

    document.getElementById('detail-execution-time').textContent = step.execution_time_ms ? `${step.execution_time_ms} ms` : 'N/A';
    document.getElementById('detail-started-at').textContent = step.started_at ? new Date(step.started_at).toLocaleString(LOCALE, { timeZone: TIMEZONE }) : 'N/A';
    document.getElementById('detail-completed-at').textContent = step.completed_at ? new Date(step.completed_at).toLocaleString(LOCALE, { timeZone: TIMEZONE }) : 'N/A';

    // Render result message from output data
    const resultMessageContainer = document.getElementById('detail-result-message');
    const resultMessageEl = resultMessageContainer.querySelector('p');

    if (step.output_data && step.output_data.message) {
        resultMessageEl.textContent = step.output_data.message;
        resultMessageEl.className = 'text-sm text-gray-700 dark:text-gray-300';
    } else {
        resultMessageEl.textContent = 'No hay mensaje de resultado disponible';
        resultMessageEl.className = 'text-sm text-gray-500 dark:text-gray-400 italic';
    }

    // Render logs
    const logsContainer = document.getElementById('step-logs');
    logsContainer.innerHTML = '';

    if (stepData.logs && stepData.logs.length > 0) {
        stepData.logs.forEach(log => {
            const logDiv = document.createElement('div');
            const logColor = logLevelColors[log.log_level] || 'text-gray-600';
            logDiv.className = `text-sm ${logColor}`;
            logDiv.innerHTML = `
                <span class="font-medium uppercase">[${log.log_level}]</span>
                <span>${log.log_message}</span>
                <span class="text-xs text-gray-500 dark:text-gray-400 ml-2">${new Date(log.created_at).toLocaleTimeString(LOCALE, { timeZone: TIMEZONE })}</span>
            `;
            logsContainer.appendChild(logDiv);
        });
    } else {
        logsContainer.innerHTML = '<p class="text-gray-500 dark:text-gray-400 text-sm">No hay registros disponibles</p>';
    }

    stepDetails.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Close step details
closeDetailsBtn.addEventListener('click', () => {
    document.getElementById('no-step-selected').classList.remove('hidden');
    document.getElementById('step-details-content').classList.add('hidden');
});

// Toggle accordion
function toggleAccordion(id) {
    const content = document.getElementById(`${id}-content`);
    const icon = document.getElementById(`${id}-icon`);

    content.classList.toggle('hidden');
    icon.classList.toggle('rotate-180');
}

// Image modal functions
function openImageModal(type) {
    const modal = document.getElementById('image-modal');
    const modalImage = document.getElementById('modal-image');

    if (type === 'front') {
        const frontImage = document.getElementById('ine-front-image');
        if (!frontImage.classList.contains('hidden')) {
            modalImage.src = frontImage.src;
            modal.classList.remove('hidden');
        }
    } else if (type === 'back') {
        const backImage = document.getElementById('ine-back-image');
        if (!backImage.classList.contains('hidden')) {
            modalImage.src = backImage.src;
            modal.classList.remove('hidden');
        }
    }
}

function closeImageModal() {
    document.getElementById('image-modal').classList.add('hidden');
}

// UI state functions
function showLoading() {
    loading.classList.remove('hidden');
    content.classList.add('hidden');
}

function showContent() {
    loading.classList.add('hidden');
    content.classList.remove('hidden');
}

function showError(message) {
    loading.classList.add('hidden');
    error.classList.remove('hidden');
    errorMessage.textContent = message;
}

function hideError() {
    error.classList.add('hidden');
}

function hideLiveIndicator() {
    const liveIndicator = document.getElementById('live-indicator');
    if (liveIndicator) {
        liveIndicator.classList.add('hidden');
    }
}

// Initialize
fetchInitialData();
