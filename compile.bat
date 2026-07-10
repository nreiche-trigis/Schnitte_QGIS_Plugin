@echo off
call "C:\Users\niklas.reiche\AppData\Local\Programs\OSGeo4W\bin\o4w_env.bat"
call "C:\Users\niklas.reiche\AppData\Local\Programs\OSGeo4W\bin\qt5_env.bat"
call "C:\Users\niklas.reiche\AppData\Local\Programs\OSGeo4W\bin\py3_env.bat"

@echo on
pyrcc5 -o resources.py resources.qrc