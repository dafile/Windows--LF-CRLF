@echo off
chcp 65001 >nul
title 行尾符号转换工具

cd /d "%~dp0"
start "" pythonw "行尾转换工具.pyw"
