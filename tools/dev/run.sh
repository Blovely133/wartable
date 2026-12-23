cd /tmp/pw && node stage.mjs "$1" "$2" 2>&1 | grep -vE "proxy|stall|404|favicon|connect_rej|Allowed|If a host|Use the Read|^$" | sort | uniq -c | sort -rn | cut -c1-900 | head -${3:-12}
