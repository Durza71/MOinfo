#!/usr/bin/env fish

set CONTAINER_NAME jaeger
set IMAGE jaegertracing/all-in-one:latest

echo "Checking for existing Jaeger container..."

if docker ps -a --format '{{.Names}}' | grep -qx $CONTAINER_NAME
    echo "Stopping existing container..."
    docker stop $CONTAINER_NAME >/dev/null

    echo "Removing existing container..."
    docker rm $CONTAINER_NAME >/dev/null
end

echo "Starting Jaeger with OTLP support..."

docker run -d \
    --name $CONTAINER_NAME \
    -e COLLECTOR_ZIPKIN_HOST_PORT=:9411 \
    -p 16686:16686 \
    -p 4317:4317 \
    -p 4318:4318 \
    jaegertracing/all-in-one:latest

if test $status -eq 0
    echo ""
    echo "Jaeger is running!"
    echo "UI: http://localhost:16686"
    echo "OTLP gRPC: http://localhost:4317"
    echo "OTLP HTTP: http://localhost:4318"
    echo ""
else
    echo "Failed to start Jaeger."
end