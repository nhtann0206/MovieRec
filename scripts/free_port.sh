#!/bin/bash

# Check if a port number was provided
if [ -z "$1" ]; then
  PORT=3000
  echo "No port specified, using default: 3000"
else
  PORT=$1
fi

# Find the process ID using the specified port
PID=$(lsof -ti:$PORT)

if [ -z "$PID" ]; then
  echo "No process is using port $PORT"
else
  echo "Found process $PID using port $PORT"
  echo "Killing process..."
  kill -9 $PID
  echo "Process killed. Port $PORT should now be available."
fi
