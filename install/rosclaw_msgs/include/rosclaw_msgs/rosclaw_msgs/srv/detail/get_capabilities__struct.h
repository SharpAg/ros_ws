// generated from rosidl_generator_c/resource/idl__struct.h.em
// with input from rosclaw_msgs:srv/GetCapabilities.idl
// generated code does not contain a copyright notice

// IWYU pragma: private, include "rosclaw_msgs/srv/get_capabilities.h"


#ifndef ROSCLAW_MSGS__SRV__DETAIL__GET_CAPABILITIES__STRUCT_H_
#define ROSCLAW_MSGS__SRV__DETAIL__GET_CAPABILITIES__STRUCT_H_

#ifdef __cplusplus
extern "C"
{
#endif

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>


// Constants defined in the message

// Include directives for member types
// Member 'robot_namespace'
#include "rosidl_runtime_c/string.h"

/// Struct defined in srv/GetCapabilities in the package rosclaw_msgs.
typedef struct rosclaw_msgs__srv__GetCapabilities_Request
{
  rosidl_runtime_c__String robot_namespace;
} rosclaw_msgs__srv__GetCapabilities_Request;

// Struct for a sequence of rosclaw_msgs__srv__GetCapabilities_Request.
typedef struct rosclaw_msgs__srv__GetCapabilities_Request__Sequence
{
  rosclaw_msgs__srv__GetCapabilities_Request * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} rosclaw_msgs__srv__GetCapabilities_Request__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'manifest'
#include "rosclaw_msgs/msg/detail/capability_manifest__struct.h"
// Member 'error_message'
// already included above
// #include "rosidl_runtime_c/string.h"

/// Struct defined in srv/GetCapabilities in the package rosclaw_msgs.
typedef struct rosclaw_msgs__srv__GetCapabilities_Response
{
  rosclaw_msgs__msg__CapabilityManifest manifest;
  bool success;
  rosidl_runtime_c__String error_message;
} rosclaw_msgs__srv__GetCapabilities_Response;

// Struct for a sequence of rosclaw_msgs__srv__GetCapabilities_Response.
typedef struct rosclaw_msgs__srv__GetCapabilities_Response__Sequence
{
  rosclaw_msgs__srv__GetCapabilities_Response * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} rosclaw_msgs__srv__GetCapabilities_Response__Sequence;

// Constants defined in the message

// Include directives for member types
// Member 'info'
#include "service_msgs/msg/detail/service_event_info__struct.h"

// constants for array fields with an upper bound
// request
enum
{
  rosclaw_msgs__srv__GetCapabilities_Event__request__MAX_SIZE = 1
};
// response
enum
{
  rosclaw_msgs__srv__GetCapabilities_Event__response__MAX_SIZE = 1
};

/// Struct defined in srv/GetCapabilities in the package rosclaw_msgs.
typedef struct rosclaw_msgs__srv__GetCapabilities_Event
{
  service_msgs__msg__ServiceEventInfo info;
  rosclaw_msgs__srv__GetCapabilities_Request__Sequence request;
  rosclaw_msgs__srv__GetCapabilities_Response__Sequence response;
} rosclaw_msgs__srv__GetCapabilities_Event;

// Struct for a sequence of rosclaw_msgs__srv__GetCapabilities_Event.
typedef struct rosclaw_msgs__srv__GetCapabilities_Event__Sequence
{
  rosclaw_msgs__srv__GetCapabilities_Event * data;
  /// The number of valid items in data
  size_t size;
  /// The number of allocated items in data
  size_t capacity;
} rosclaw_msgs__srv__GetCapabilities_Event__Sequence;

#ifdef __cplusplus
}
#endif

#endif  // ROSCLAW_MSGS__SRV__DETAIL__GET_CAPABILITIES__STRUCT_H_
