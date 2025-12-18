
# Git Clone

# Modification Log



# Build 
```
source /opt/ros/galactic/setup.bash
colcon build --merge-install
source install/setup.bash
```

# Run
1. Team loading
```
ros2 launch mbzirc_ign competition.launch.py world:=coast config_file:=`ros2 pkg prefix mbzirc_ign`/share/mbzirc_ign/config/coast/config_team.yaml
```

2. Topview Camera Sensor 
```
ros2 run ros_ign_bridge parameter_bridge /topview_camera/image_raw@sensor_msgs/msg/Image@ignition.msgs.Image
ros2 run ros_ign_bridge parameter_bridge /usv/topview_camera/image_raw@sensor_msgs/msg/Image@ignition.msgs.Image
rviz2
```

3. controller
```
ros2 run controller usv_controller
```

4. Radar Sensor Conversion 
```

```

5. 3D model loading 
```

```

# Reference
1. original model file 
https://app.gazebosim.org/

2. new 3d model file 
https://free3d.com/3d-models
https://www.fab.com/category
https://sketchfab.com/3d-models (fbx to obj, mtl) 
https://sketchfab.com/3d-models/cargo-vessel-ca55e4c9c25f46e0826ce328df8ef96c (boat collection)