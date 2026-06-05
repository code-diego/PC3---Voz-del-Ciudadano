function confirmarAccion(mensaje) {
    return confirm(mensaje || '¿Está seguro de realizar esta acción?');
}

document.addEventListener('DOMContentLoaded', () => {
    // 1. Cerrar mensajes flash despues de 5 segundos
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach(msg => {
        const closeBtn = msg.querySelector('.flash-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                msg.style.opacity = '0';
                setTimeout(() => msg.remove(), 300);
            });
        }

        setTimeout(() => {
            if (msg.parentNode) {
                msg.style.transition = 'opacity 0.5s ease';
                msg.style.opacity = '0';
                setTimeout(() => msg.remove(), 500);
            }
        }, 5000);
    });

    // 2. Validacion de DNI en tiempo real (solo numeros, max 8 digitos)
    const dniInputs = document.querySelectorAll('.dni-input');
    dniInputs.forEach(input => {
        input.addEventListener('input', (e) => {
            let value = e.target.value.replace(/\D/g, '');
            if (value.length > 8) {
                value = value.slice(0, 8);
            }
            e.target.value = value;

            const hint = document.getElementById('dniHint');
            const error = document.getElementById('dniError');

            if (value.length === 8) {
                if (hint) hint.style.color = 'var(--success)';
                if (error) error.style.display = 'none';
            } else if (value.length > 0) {
                if (hint) hint.style.color = 'var(--warning)';
                if (error) {
                    error.style.display = 'block';
                    error.textContent = `Faltan ${8 - value.length} dígitos`;
                }
            } else {
                if (hint) hint.style.color = 'var(--text-muted)';
                if (error) error.style.display = 'none';
            }
        });

        const form = input.closest('form');
        if (form) {
            form.addEventListener('submit', (e) => {
                if (input.value.length !== 8) {
                    e.preventDefault();
                    alert('El DNI ingresado debe tener exactamente 8 dígitos numéricos.');
                    input.focus();
                }
            });
        }
    });

    // 3. Contadores de caracteres para el formulario de crear propuesta
    const tituloInput = document.getElementById('titulo');
    if (tituloInput) {
        const countSpan = document.getElementById('tituloCount');
        tituloInput.addEventListener('input', () => {
            if (countSpan) countSpan.textContent = tituloInput.value.length;
        });
    }

    const descTextarea = document.getElementById('descripcion');
    if (descTextarea) {
        const countSpan = document.getElementById('descripcionCount');
        descTextarea.addEventListener('input', () => {
            if (countSpan) countSpan.textContent = descTextarea.value.length;
        });
    }

    const justTextarea = document.getElementById('justificacion');
    if (justTextarea) {
        const countSpan = document.getElementById('justificacionCount');
        justTextarea.addEventListener('input', () => {
            if (countSpan) countSpan.textContent = justTextarea.value.length;
        });
    }
});
