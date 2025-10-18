# Use Alpine for a tiny image
FROM alpine:latest

# Set working directory
WORKDIR /pb

# Download PocketBase (latest release)
ADD https://github.com/pocketbase/pocketbase/releases/download/v0.30.2/pocketbase_0.30.2_linux_amd64.zip /pb/pocketbase.zip

# Install unzip and extract
RUN apk add --no-cache unzip && \
    unzip pocketbase.zip && \
    rm pocketbase.zip && \
    chmod +x pocketbase

# Copy your migrations or init data (optional)
# COPY pb_migrations/ ./pb_migrations/

# Expose PocketBase port
EXPOSE 8090

# Run PocketBase
CMD ["./pocketbase", "serve", "--http", "0.0.0.0:8090"]
