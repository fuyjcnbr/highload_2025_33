#!/bin/sh


#psql postgresql://root:root@$POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT/test_db -U root -a -f init_root.sql


nohup uv run server.py > /server.out 2>&1 &

nohup uv run locust -f /locustfile.py > /locust.out  2>&1 &


sleep infinity