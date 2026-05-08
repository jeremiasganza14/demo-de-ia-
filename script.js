const chatForm = document.getElementById('chatForm');
const userInput = document.getElementById('userInput');
const chatMessages = document.getElementById('chatMessages');
const terminalLogs = document.getElementById('terminalLogs');
const leadsTableBody = document.getElementById('leadsTableBody');

// --- MODAL LÓGICA ---
const welcomeModal = document.getElementById('welcomeModal');
const startDemoBtn = document.getElementById('startDemoBtn');
if (startDemoBtn) {
    startDemoBtn.addEventListener('click', () => {
        welcomeModal.classList.add('hidden');
        userInput.focus();
    });
}

function addLog(message, color = "#4ade80") {
    const p = document.createElement('p');
    p.style.color = color;
    p.textContent = `> ${new Date().toLocaleTimeString()} - ${message}`;
    terminalLogs.appendChild(p);
    terminalLogs.scrollTop = terminalLogs.scrollHeight;
}

let sessionId = "demo_" + Math.random().toString(36).substring(7);

const resetDemoBtn = document.getElementById('resetDemoBtn');
if (resetDemoBtn) {
    resetDemoBtn.addEventListener('click', async () => {
        if(confirm("¿Seguro que querés borrar la agenda y vaciar el chat para empezar una demo de cero?")) {
            await fetch('/api/clear-orders', { method: 'POST' });
            fetchLeads();
            
            chatMessages.innerHTML = '<div class="message bot-message">¡Hola! Somos la Clínica Estética Dra. Martina ✨. ¿En qué podemos ayudarte hoy?</div>';
            terminalLogs.innerHTML = '<p style="color: #60a5fa;">> Sistema conectado a WhatsApp Business.</p><p>> Memoria cargada. Esperando consultas médicas...</p>';
            
            sessionId = "demo_" + Math.random().toString(36).substring(7);
            addLog(`[SYSTEM] Demo reiniciada. Agenda vaciada. Nueva memoria activada.`, '#ffbd2e');
        }
    });
}

chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const message = userInput.value.trim();
    if (!message) return;

    appendMessage(message, 'user');
    userInput.value = '';
    
    addLog(`[USER INPUT] Analizando intención del paciente...`, '#fef08a');
    
    const typingId = showTypingIndicator();

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: message, session_id: sessionId })
        });

        const data = await response.json();
        removeMessage(typingId);

        if (response.ok) {
            appendMessage(data.reply, 'bot');
            addLog(`[AI RECEPTIONIST] Respuesta enviada. Evaluando disponibilidad.`, '#60a5fa');
            fetchLeads();
        } else {
            appendMessage('Error en el servidor.', 'bot');
            addLog(`[ERROR] Fallo en la API.`, '#f87171');
        }
    } catch (error) {
        removeMessage(typingId);
        appendMessage('Error de red.', 'bot');
        addLog(`[ERROR] Conexión perdida.`, '#f87171');
    }
});

function appendMessage(text, sender) {
    const msgDiv = document.createElement('div');
    msgDiv.classList.add('message');
    msgDiv.classList.add(sender === 'user' ? 'user-message' : 'bot-message');
    msgDiv.innerHTML = text.replace(/\n/g, '<br>');
    chatMessages.appendChild(msgDiv);
    chatMessages.parentElement.scrollTop = chatMessages.parentElement.scrollHeight;
}

function showTypingIndicator() {
    const id = 'typing-' + Date.now();
    const msgDiv = document.createElement('div');
    msgDiv.id = id;
    msgDiv.classList.add('message', 'bot-message');
    msgDiv.textContent = 'escribiendo...';
    chatMessages.appendChild(msgDiv);
    chatMessages.parentElement.scrollTop = chatMessages.parentElement.scrollHeight;
    return id;
}

function removeMessage(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

async function fetchLeads() {
    try {
        const response = await fetch('/api/orders');
        const data = await response.json();
        
        if (data.orders && data.orders.length > 0) {
            leadsTableBody.innerHTML = ''; 
            data.orders.forEach(order => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><b>${order.Paciente || '-'}</b></td>
                    <td>${order.DNI || '-'}</td>
                    <td>${order.Tratamiento || '-'}</td>
                    <td><span class="badge">${order.Horario || '-'}</span></td>
                `;
                leadsTableBody.appendChild(tr);
            });
            addLog(`[DATABASE] Agenda Sincronizada. Turnos totales: ${data.orders.length}`, '#a78bfa');
        } else {
            leadsTableBody.innerHTML = '<tr><td colspan="4" style="text-align: center; color: #888;">Agenda libre. Esperando nuevos turnos...</td></tr>';
        }
    } catch (e) {
        console.error("Error fetching orders");
    }
}

setInterval(fetchLeads, 5000);
fetchLeads();
