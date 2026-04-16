 
FROM consul:1.15.4

# Copy custom configuration
COPY config/consul-config.json /consul/config/consul-config.json

# Create data directory
RUN mkdir -p /consul/data && \
    chown -R consul:consul /consul

# Expose ports
# 8500: HTTP API and UI
# 8600: DNS
# 8300: Server RPC
# 8301: Serf LAN
# 8302: Serf WAN
# 8502: gRPC
EXPOSE 8500 8600 8300 8301 8302 8502

# Health check
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD consul operator raft list-peers || exit 1

# Start Consul with custom config
CMD ["consul", "agent", "-config-file=/consul/config/consul-config.json"]