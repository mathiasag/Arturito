SHELL := /bin/bash
PYTHON ?= python3
PIO ?= pio
ROS_WS := recolector_de_frutas/ros2_ws
ROS_SOURCES := src ../../vision_estereo/ros_pkgs

.PHONY: test ros-build ros-test firmware-build firmware-test firmware-changed-test android-build

# Pruebas de lógica sin conectar el robot ni iniciar ROS.
test:
	PYTHON="$(PYTHON)" bash scripts/test_local.sh

# Los cuatro paquetes ROS comparten el mismo overlay.
ros-build:
	cd $(ROS_WS) && source /opt/ros/jazzy/setup.bash && colcon build --symlink-install --base-paths $(ROS_SOURCES)

ros-test:
	cd $(ROS_WS) && source /opt/ros/jazzy/setup.bash && source install/setup.bash && ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST colcon test --base-paths $(ROS_SOURCES) && colcon test-result --verbose

# Compila los firmwares vigentes del robot; no flashea.
firmware-build:
	cd recolector_de_frutas/firmware/base && $(PIO) run -e ros
	cd pruebas-esp32/20-brazo-coordinado && $(PIO) run -e ros

firmware-test:
	cd recolector_de_frutas/firmware/base && $(PIO) test -e native
	cd pruebas-esp32/20-brazo-coordinado && $(PIO) test -e native

firmware-changed-test:
	PIO="$(PIO)" bash scripts/test_firmware_changed.sh

android-build:
	cd recolector_de_frutas/app/android-app && ./gradlew assembleDebug testDebugUnitTest
