QT += core gui qml quick quickcontrols2 dbus network
CONFIG += c++17 release link_pkgconfig
PKGCONFIG += libsystemd
TARGET = phonelink
TEMPLATE = app
HEADERS += src/backend.h src/tray.h src/theme.h src/translator.h src/watchdog.h
SOURCES += src/main.cpp src/backend.cpp src/tray.cpp src/theme.cpp src/translator.cpp src/watchdog.cpp
RESOURCES += src/resources.qrc
