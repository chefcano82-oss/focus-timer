# Focus Timer

Pomodoro CLI para Windows con log de sesiones y notificaciones de escritorio.

## Requisitos

- Python 3.8+

## Uso

```bash
python focus_timer.py
```

O en Windows, doble clic en `start.bat`.

## Modos

| Opción | Modo | Trabajo | Descanso |
|--------|------|---------|---------|
| 1 | Pomodoro clásico | 25 min | 5 min |
| 2 | Sesión larga | 50 min | 10 min |
| 3 | Sprint rápido | 15 min | 3 min |
| 4 | Personalizado | libre | libre |

## Estadísticas

Elige la opción `5` para ver sesiones completadas y minutos acumulados del día e histórico total.

Las sesiones se guardan en `focus_log.json` (excluido del repo).
