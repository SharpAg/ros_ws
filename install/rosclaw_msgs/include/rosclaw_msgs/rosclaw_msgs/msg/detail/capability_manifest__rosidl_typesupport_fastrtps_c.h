// generated from rosidl_typesupport_fastrtps_c/resource/idl__rosidl_typesupport_fastrtps_c.h.em
// with input from rosclaw_msgs:msg/CapabilityManifest.idl
// generated code does not contain a copyright notice
#ifndef ROSCLAW_MSGS__MSG__DETAIL__CAPABILITY_MANIFEST__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_
#define ROSCLAW_MSGS__MSG__DETAIL__CAPABILITY_MANIFEST__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_


#include <stddef.h>
#include "rosidl_runtime_c/message_type_support_struct.h"
#include "rosidl_typesupport_interface/macros.h"
#include "rosclaw_msgs/msg/rosidl_typesupport_fastrtps_c__visibility_control.h"
#include "rosclaw_msgs/msg/detail/capability_manifest__struct.h"
#include "fastcdr/Cdr.h"

#ifdef __cplusplus
extern "C"
{
#endif

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
bool cdr_serialize_rosclaw_msgs__msg__CapabilityManifest(
  const rosclaw_msgs__msg__CapabilityManifest * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
bool cdr_deserialize_rosclaw_msgs__msg__CapabilityManifest(
  eprosima::fastcdr::Cdr &,
  rosclaw_msgs__msg__CapabilityManifest * ros_message);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
size_t get_serialized_size_rosclaw_msgs__msg__CapabilityManifest(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
size_t max_serialized_size_rosclaw_msgs__msg__CapabilityManifest(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
bool cdr_serialize_key_rosclaw_msgs__msg__CapabilityManifest(
  const rosclaw_msgs__msg__CapabilityManifest * ros_message,
  eprosima::fastcdr::Cdr & cdr);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
size_t get_serialized_size_key_rosclaw_msgs__msg__CapabilityManifest(
  const void * untyped_ros_message,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
size_t max_serialized_size_key_rosclaw_msgs__msg__CapabilityManifest(
  bool & full_bounded,
  bool & is_plain,
  size_t current_alignment);

ROSIDL_TYPESUPPORT_FASTRTPS_C_PUBLIC_rosclaw_msgs
const rosidl_message_type_support_t *
ROSIDL_TYPESUPPORT_INTERFACE__MESSAGE_SYMBOL_NAME(rosidl_typesupport_fastrtps_c, rosclaw_msgs, msg, CapabilityManifest)();

#ifdef __cplusplus
}
#endif

#endif  // ROSCLAW_MSGS__MSG__DETAIL__CAPABILITY_MANIFEST__ROSIDL_TYPESUPPORT_FASTRTPS_C_H_
