// ===== DRAG AND DROP FOR KANBAN BOARD =====
 
document.addEventListener('DOMContentLoaded', function () {
    const taskCards = document.querySelectorAll('.task-card');
    const kanbanColumns = document.querySelectorAll('.kanban-column');
 
    if (!taskCards.length) return;
 
    let draggedCard = null;
 
    // Add drag events to task cards
    taskCards.forEach(card => {
        card.addEventListener('dragstart', function () {
            draggedCard = card;
            setTimeout(() => card.classList.add('dragging'), 0);
        });
 
        card.addEventListener('dragend', function () {
            card.classList.remove('dragging');
            kanbanColumns.forEach(col => col.classList.remove('drag-over'));
            draggedCard = null;
        });
    });
 
    // Add drop events to columns
    kanbanColumns.forEach(column => {
        column.addEventListener('dragover', function (e) {
            e.preventDefault();
            column.classList.add('drag-over');
        });
 
        column.addEventListener('dragleave', function () {
            column.classList.remove('drag-over');
        });
 
        column.addEventListener('drop', function (e) {
            e.preventDefault();
            column.classList.remove('drag-over');
 
            if (!draggedCard) return;
 
            const newStatus = column.dataset.status;
            const taskId = draggedCard.dataset.taskId;
            const projectId = draggedCard.dataset.projectId;
 
            // Move card visually
            const cardsContainer = column.querySelector('.kanban-cards');
            cardsContainer.appendChild(draggedCard);
 
            // Remove empty message if present
            const emptyMsg = cardsContainer.querySelector('.empty-col');
            if (emptyMsg) emptyMsg.remove();
 
            // Update counts
            updateCounts();
 
            // Send status update to server
            const form = document.createElement('form');
            form.method = 'POST';
            form.action = `/projects/${projectId}/task/${taskId}/status/`;
            form.style.display = 'none';
 
            const csrfInput = document.createElement('input');
            csrfInput.type = 'hidden';
            csrfInput.name = 'csrfmiddlewaretoken';
            csrfInput.value = getCookie('csrftoken');
 
            const statusInput = document.createElement('input');
            statusInput.type = 'hidden';
            statusInput.name = 'status';
            statusInput.value = newStatus;
 
            form.appendChild(csrfInput);
            form.appendChild(statusInput);
            document.body.appendChild(form);
            form.submit();
        });
    });
 
    function updateCounts() {
        kanbanColumns.forEach(col => {
            const count = col.querySelectorAll('.task-card').length;
            const countEl = col.querySelector('.task-count');
            if (countEl) countEl.textContent = count;
        });
    }
 
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
 
    // ===== AUTO HIDE MESSAGES =====
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 3000);
    });
});