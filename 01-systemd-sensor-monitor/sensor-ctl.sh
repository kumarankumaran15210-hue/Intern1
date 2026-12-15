#!/bin/bash
SERVICE="elang-sensor-monitor.service"

case "$1" in
    start|stop|restart|status)
        sudo systemctl "$1" "$SERVICE"
        ;;
    logs)
        if [ -n "$2" ]; then
            journalctl -u "$SERVICE" -n "$2" --no-pager
        else
            journalctl -u "$SERVICE" -f
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|status|logs [count]}"
        exit 1
        ;;
esac
