# Distributed under the OSI-approved BSD 3-Clause License.  See accompanying
# file Copyright.txt or https://cmake.org/licensing for details.

cmake_minimum_required(VERSION 3.5)

file(MAKE_DIRECTORY
  "/home/pi/ros_ws/src/micro_ros_agent"
  "/home/pi/ros_ws/build/microxrcedds_agent"
  "/home/pi/ros_ws/build/microxrcedds_agent/uagent-prefix"
  "/home/pi/ros_ws/build/microxrcedds_agent/uagent-prefix/tmp"
  "/home/pi/ros_ws/build/microxrcedds_agent/uagent-prefix/src/uagent-stamp"
  "/home/pi/ros_ws/build/microxrcedds_agent/uagent-prefix/src"
  "/home/pi/ros_ws/build/microxrcedds_agent/uagent-prefix/src/uagent-stamp"
)

set(configSubDirs )
foreach(subDir IN LISTS configSubDirs)
    file(MAKE_DIRECTORY "/home/pi/ros_ws/build/microxrcedds_agent/uagent-prefix/src/uagent-stamp/${subDir}")
endforeach()
if(cfgdir)
  file(MAKE_DIRECTORY "/home/pi/ros_ws/build/microxrcedds_agent/uagent-prefix/src/uagent-stamp${cfgdir}") # cfgdir has leading slash
endif()
