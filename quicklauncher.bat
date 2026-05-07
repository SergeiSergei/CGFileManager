@echo off

REM Ask for user input


echo 4 APUC 1 - open Sh04 Animation Publish Usd Cam v001
echo 4 AWM 1  - open Sh04 Animation Working Maya
echo prop fish MH (lowercase asset name) - open prop Fish/Modeling/Houdini
echo vehi e RM (lowercase asset name) - open vehi Excavator/Rigging/Maya
echo env room MPU 1 - open  env Room Modeling Publish Usd v001
echo(

echo ce char patrick MH - create character patrick 
echo ce shot Sh05 - create shot "Sh05"
echo(
echo(
echo XXXXXXXXXXXXXXXX


set /p user_input=

REM Run Python script and pass the input
python "C:/Users/shaba/PycharmProjects/CGFileManager/CGFileManager.py" %user_input%





