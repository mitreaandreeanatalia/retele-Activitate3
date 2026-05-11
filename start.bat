@echo off
echo Pornire server...
start cmd /k python server.py

timeout /t 2

echo Pornire client...
start cmd /k python client.py