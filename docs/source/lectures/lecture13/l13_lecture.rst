====================================================
Lecture
====================================================

Before Class
------------

Three steps to do before class. Each has its commands.

#. Update your copy of the course repository, from ``~/ros2_ws/src/enpm702-fall-2026-ros`` (assuming you have already followed the `instructions <../../setup/ros_setup.html#ros-2-workspace>`__):

   .. code-block:: bash

      git fetch upstream
      git merge --no-edit upstream/main
      git push

#. Install and build the simulation, in ``rosbot_sim``, with the :doc:`ROSbot Simulation </setup/rosbot_simulation>` page. Its last command starts Gazebo with the ROSbot; the first start is the slowest:

   .. code-block:: bash

      ros2 launch gp2_bringup gp2_sim.launch.py

#. Build this lecture's package, ``L13/l13_rosbot``, from ``~/ros2_ws``:

   .. code-block:: bash

      colcon build --packages-select l13_rosbot
      source install/setup.bash

In class, I do not explain these commands. Every student was asked to do the shell exercises on ReadTheDocs, which cover them.

Code for This Lecture
---------------------

The ``L13`` folder of the course repository holds one package, ``l13_rosbot``. It has five nodes and one launch file:

.. code-block:: text

   enpm702-fall-2026-ros/L13/l13_rosbot/
   ├── CMakeLists.txt
   ├── package.xml
   ├── include/l13_rosbot/
   │   ├── dock_frame_node.hpp
   │   ├── pan_frame_node.hpp
   │   ├── dock_listener_node.hpp
   │   ├── nearest_point_node.hpp
   │   └── kdl_point_node.hpp
   ├── launch/
   │   └── l13_launch.py
   └── src/
       ├── dock_frame_main.cpp
       ├── dock_frame_node.cpp
       ├── pan_frame_main.cpp
       ├── pan_frame_node.cpp
       ├── dock_listener_main.cpp
       ├── dock_listener_node.cpp
       ├── nearest_point_main.cpp
       ├── nearest_point_node.cpp
       ├── kdl_point_main.cpp
       └── kdl_point_node.cpp

Each listing below names its file and quotes its line numbers. The launch file ``l13_launch.py`` starts four of the nodes (``dock_frame_node``, ``pan_frame_node``, ``dock_listener_node`` and ``nearest_point_node``), each with ``use_sim_time`` set to true.

The lecture is also an interactive web page that runs in your browser: you can move the sliders of the figures, play the motions and pick frames in the frame tree. The :doc:`l13_interactive` page says how to open it. Each figure below is a still picture of one slide of that page, and the text names what you can do there.

Coordinate Frames
-----------------

Every position and orientation is measured in a **coordinate frame**. Converting it from one frame to another lets every part of a system agree on where things are.

Why Frames
^^^^^^^^^^

A mobile robot, an arm and a car each see objects with sensors and must act on them. Each needs to know where the objects are in another frame. The three examples below use the same idea. The object stands still, and its numbers change with the frame you measure them in.

In all three tables, the positions are chosen for the example. The ROSbot's camera mount is the simulation's.

A Robot Drives to What It Sees
""""""""""""""""""""""""""""""

The camera sees a ball. To reach it, the robot needs the ball in its own frame and in the world.

.. figure:: /_static/images/l13/story_rosbot.png
   :width: 100%
   :alt: A 3D view of the ROSbot standing on a grid. A green see-through pyramid, the camera's field of view, opens ahead of the robot and holds an orange ball. The axes of three frames are drawn and named: camera, base_link and odom. A table on the right gives the ball's x, y and z in meters in each frame: camera 1.32, 0.55, -0.13; base_link 1.30, 0.55, 0.06; odom 0.80, 0.15, 0.06.

   The ball in three frames. In the table, 1 is the camera, 2 is ``base_link`` and 3 is ``odom``.

- The camera measures the ball from where it sits: :math:`x` along its view and :math:`y` to its left. It sees 60° by 36°. Its image uses a second frame, ``oak_rgb_camera_optical_frame``: :math:`z` forward, :math:`x` right and :math:`y` down (REP 103).
- ``base_link`` is the robot's body. The robot steers in this frame: it turns until the ball is straight ahead, then drives.
- ``odom`` stays put while the robot drives. The ball does not move, so its ``odom`` numbers never change.

In the interactive slides, Play turns the robot on the spot toward the ball, then drives it straight until the ball is 0.30 m ahead of ``base_link``. At the end, the ball is at (0.32, 0.00, -0.13) m in the camera frame and at (0.30, 0.00, 0.06) m in ``base_link``. In ``odom`` it is still at (0.80, 0.15, 0.06) m.

A Gripper Grasps What Its Camera Sees
"""""""""""""""""""""""""""""""""""""

A camera on the gripper sees a cube. The arm moves from its base, so it needs the cube in the base frame.

.. figure:: /_static/images/l13/story_arm.png
   :width: 100%
   :alt: A 3D view of a robotic arm drawn as a see-through model, bent over a gray stand that holds an orange cube. A red box, the camera, sits on the side of the gripper at the top, with a green see-through pyramid pointing at the cube. Four frames are drawn and named: camera and end_effector_link at the gripper, base at the foot of the arm, and world on the floor to the right. A table gives the cube's x, y and z in meters: camera 0.45, 0.00, 0.00; end_effector_link -0.41, 0.05, 0.41; base 0.47, -0.88, 1.20; world -1.13, 0.02, 1.20.

   The cube in four frames. In the table, 1 is the camera, 2 is ``end_effector_link``, 3 is ``base`` and 4 is ``world``.

- The camera rides on the gripper. It measures the cube from there, so its numbers change at every step of the motion.
- ``end_effector_link`` is the point between the fingers, with no part of its own. In the interactive slides, Play moves the arm until the cube is at (0, 0, 0) in this frame. To grasp the cube, the gripper also needs its orientation: a frame of its own.
- The base is bolted to the floor. The cube does not move, so its numbers in ``base`` stay the same: (0.47, -0.88, 1.20) m.
- ``world`` is fixed to the room, here at a corner of the cell. The base is bolted at a known place in it, so a second arm or a conveyor placed in ``world`` can use the same numbers for the cube: (-1.13, 0.02, 1.20) m.

The Play motion is the last second of the arm's own recorded motion, before the gripper ends level with its fingers vertical. At the end, the cube is at (-0.09, -0.06, -0.20) m in the camera frame. The cube stands where the fingertips end. The ``world`` frame sits at (1.6, -0.9, 0) m in the base frame, chosen for this example. The camera's field of view, 60° by 36°, is the one of the ROSbot's camera, chosen for this example.

A Car Places a Pedestrian on the Road
"""""""""""""""""""""""""""""""""""""

The car's camera sees a pedestrian ahead. To plan its stop, the car needs where the pedestrian stands on the map.

.. figure:: /_static/images/l13/story_car.png
   :width: 100%
   :alt: A 3D view of a white see-through Tesla Model 3 in the right lane of a two-lane road, with a crosswalk ahead and a small orange pedestrian standing on it. A green see-through pyramid, the camera's field of view, opens ahead of the car. The axes of three frames are drawn and named: camera, behind the windshield; base_link, on the road under the rear axle; and map, at the start of the road. A table gives the pedestrian's x, y and z in meters: camera 24.93, 1.15, -1.32; base_link 26.50, 1.15, 0.00; map 26.50, -0.60, 0.00.

   The pedestrian in three frames. In the table, 1 is the camera, 2 is ``base_link`` and 3 is ``map``.

- The camera looks forward from behind the windshield, 1.32 m above the road. In the interactive slides, Play drives the car up to the crosswalk, and the camera's numbers shrink as it drives.
- ``base_link`` sits on the road under the rear axle. The car plans its stop in this frame: how far ahead, how far to the side.
- ``map`` is fixed to the road. The pedestrian stands still, so the ``map`` numbers stay the same while the car drives: (26.50, -0.60, 0.00) m.

The car stops 3 m before the crosswalk. At the end of the motion, the pedestrian is at (6.57, 1.15, -1.32) m in the camera frame and at (8.14, 1.15, 0.00) m in ``base_link``. The camera's field of view, 60° by 36°, is the one of the ROSbot's camera, chosen for this example.

Frames of a Robot
^^^^^^^^^^^^^^^^^

Every part of a robot has its own frame, and so does the world.

.. admonition:: Coordinate frame
   :class: tip

   An origin and three perpendicular axes, :math:`x`, :math:`y` and :math:`z`. Positions and orientations are measured from the origin, along the axes.

.. figure:: /_static/images/l13/frame_definition.png
   :width: 70%
   :alt: A 3D view of two frames. The one tagged 1, odom, sits at the lower left, and the one tagged 2, base_link, sits inside an almost transparent ROSbot that is turned to the left. Each frame has a red x axis, a green y axis and a blue z axis. An orange point tagged 3 floats above the floor, joined to both frame origins by a dashed line.

   Two frames, tagged 1 and 2, and one point, tagged 3.

- Tag 1, ``odom``, and tag 2, ``base_link``, are two frames, each an origin and three axes: :math:`x` red, :math:`y` green, :math:`z` blue. By REP 103, the axes are right-handed: :math:`x` forward, :math:`y` left, :math:`z` up on a robot.
- ``base_link`` is "rigidly attached to the mobile robot base" (REP 105). On the ROSbot it sits on the floor under the robot's center, 0.0425 m below the body and the wheel axles, and it moves and turns with the robot.
- Tag 3 is one point. Measured from ``odom``, it is at (0.95, 0.42, 0.15) m. Measured from ``base_link``, it is at (0.64, 0.21, 0.15) m. The dashed lines are the two measurements. The robot is turned 35° to the left. The robot is drawn to scale (0.20 m long), so the scene is small, and the positions are chosen for this example.

In the interactive slides, you can turn the view with the mouse.

Stamped Messages Name Their Frame
"""""""""""""""""""""""""""""""""

A message with a header, a stamped type, carries the frame's name in ``header.frame_id``. A bare ``geometry_msgs/msg/Point`` or ``Pose`` has no header and names no frame.

- A scan message on ``/scan`` carries ``frame_id: laser``. It holds ranges measured from the lidar, in ``laser``.
- An odometry message on ``/odometry/filtered`` carries ``frame_id: odom`` and ``child_frame_id: base_link``. It says where ``base_link`` is, in ``odom``.

.. code-block:: text
   :caption: The header of a scan, from ``ros2 topic echo --once /scan``
   :emphasize-lines: 5

   header:
     stamp:
       sec: 91
       nanosec: 500000000
     frame_id: laser

.. code-block:: text
   :caption: The header of the odometry, from ``ros2 topic echo --once --no-arr /odometry/filtered``
   :emphasize-lines: 5, 6

   header:
     stamp:
       sec: 4
       nanosec: 296000000
     frame_id: odom
   child_frame_id: base_link

.. dropdown:: The whole scan message, ``sensor_msgs/msg/LaserScan``
   :class-container: sd-border-secondary

   Measured in the course simulation. The arrays are cut to 4 items.

   .. code-block:: text

      header:
        stamp:
          sec: 91
          nanosec: 500000000
        frame_id: laser
      angle_min: -3.1415927410125732
      angle_max: 3.1415927410125732
      angle_increment: 0.002095093484967947
      time_increment: 0.0
      scan_time: 0.0
      range_min: 0.05000000074505806
      range_max: 30.0
      ranges:
      - 16.942617416381836
      - 16.94057273864746
      - 16.943878173828125
      - 16.932048797607422
      - ... (2996 more)
      intensities:
      - 0.0
      - 0.0
      - 0.0
      - 0.0
      - ... (2996 more)
      ---

.. dropdown:: The whole odometry message, ``nav_msgs/msg/Odometry``
   :class-container: sd-border-secondary

   Measured in the course simulation, with ``--no-arr``, so the covariance arrays are not printed.

   .. code-block:: text

      header:
        stamp:
          sec: 4
          nanosec: 296000000
        frame_id: odom
      child_frame_id: base_link
      pose:
        pose:
          position:
            x: -1.3102308473429023e-18
            y: 1.541418211327528e-21
            z: 0.0
          orientation:
            x: 0.0
            y: 0.0
            z: 0.0008359266308046724
            w: 0.9999996506132729
        covariance: '<array type: double[36]>'
      twist:
        twist:
          linear:
            x: -2.5112126439220614e-18
            y: 0.0
            z: 0.0
          angular:
            x: 0.0
            y: 0.0
            z: -0.0021448003828776984
        covariance: '<array type: double[36]>'
      ---

One Point, Two Sets of Numbers
""""""""""""""""""""""""""""""

One point, read in two frames: ``odom``, fixed to the world, and ``base_link``, fixed to the robot.

.. figure:: /_static/images/l13/point_two_frames.png
   :width: 70%
   :alt: A 3D view of a large grid. The odom frame, with red, green and blue axes, is at the lower left. The ROSbot, very small, stands to the right with its base_link frame. An orange point floats above the floor, joined to the origin of each frame by a dashed line.

   The point at (3, 1, 0.5) m in ``odom``, with the robot at (2, -1, 0) m and turned 30°.

In the interactive slides, six sliders move the point in :math:`x`, :math:`y` and :math:`z` and the robot in :math:`x`, :math:`y` and yaw, and the page shows both sets of numbers. The figure shows the start values: the point at (3, 1, 0.5) m in ``odom``, and the robot at (2, -1, 0) m with a yaw of 30°. The point is at (1.87, 1.23, 0.50) m in ``base_link``.

A point that stands still keeps its ``odom`` numbers when the robot turns, and its ``base_link`` numbers change.

Why a Robot Needs Several Frames
""""""""""""""""""""""""""""""""

Each sensor measures from where it is mounted, and each decision needs its own frame:

.. list-table::
   :header-rows: 1
   :widths: 30 22 48

   * - Question
     - Natural frame
     - Why this frame
   * - Where is the wall the lidar sees?
     - ``laser``
     - The lidar measures ranges and angles from itself.
   * - Is the wall in front of the robot?
     - ``base_link``
     - :math:`x` is forward of the robot's body, whatever the lidar's mounting.
   * - Where is the wall in the building?
     - ``odom``
     - It stays in place while the robot moves.

The same wall has three answers. To go from one to the next, you need where each frame is in the other one. That is what this lecture gives you.

The Frame Names of REP 105
""""""""""""""""""""""""""

A shared naming standard, REP 105 [1]_, names four frames and joins them in one chain, so any node can use any robot.

.. figure:: /_static/images/l13/rep105_chain.png
   :width: 100%
   :alt: Four rounded boxes in a row, joined by arrows that point to the right: earth, map, odom and base_link. The boxes for earth and map have dashed edges. The boxes for odom and base_link have solid edges.

   The REP 105 chain. Each arrow goes from a parent to its child.

- Each arrow goes from a parent to its child: "The ``map`` frame is the parent of ``odom``, and ``odom`` is the parent of ``base_link``".
- Both ``map`` and ``odom`` locate the robot, but only ``odom`` is attached to ``base_link``: "each frame can only have one parent".
- A dashed box means that nothing publishes that frame in the course simulation.

In the interactive slides, a card opens when you hover over a frame. The cards quote REP 105's source (``rep-0105.rst``, status Active, created 27 October 2010). Here is what each says:

- ``earth``: "The coordinate frame called ``earth`` is the origin of ECEF". ECEF means Earth-Centered, Earth-Fixed: a frame at the center of the Earth that turns with it. It is "designed to allow the interaction of multiple robots in different map frames". "If the application only needs one map the ``earth`` coordinate frame is not expected to be present". Here: not in the course simulation.
- ``map``: "a world fixed frame, with its Z-axis pointing upwards". The robot's pose in it "should not significantly drift over time", but it "can change in discrete jumps at any time": a localization node corrects the pose when new sensor data arrives. Here: not used. Nothing publishes it in the course simulation.
- ``odom``: "a world-fixed frame". The robot's pose in it "can drift over time, without any bounds", but it is "guaranteed to be continuous": it changes "without discrete jumps". It is "computed based on an odometry source, such as wheel odometry, visual odometry or an inertial measurement unit". Here: the ROSbot starts at its origin, and the ``ekf`` publishes ``odom`` to ``base_link``.
- ``base_link``: "rigidly attached to the mobile robot base". It "can be attached to the base in any arbitrary position or orientation": each robot picks a point. Here: on the floor under the ROSbot's center, :math:`x` forward, :math:`y` left.

The ROSbot's Frames in the Simulation
"""""""""""""""""""""""""""""""""""""

The next figure shows the ROSbot's model with the axes of two of its frames: :math:`x` is red, :math:`y` green, :math:`z` blue.

.. figure:: /_static/images/l13/rosbot_frames.png
   :width: 70%
   :alt: A 3D view of the ROSbot drawn as a see-through model, tilted from the front left. Two sets of axes are drawn and named: base_link, low on the robot between the wheels, and laser, higher up near the top of the robot. Each set has a red, a green and a blue arrow.

   Two frames of the ROSbot: ``base_link`` and ``laser``.

In the interactive slides, you tick the frames to draw. A box selects all 25 frames of the ROSbot in the simulation, with their names, as RViz draws them. The names of all 25 cover one another, so the slide also lets you tick six frames one at a time. Each says where it is:

- ``base_link``: the robot's body frame, at its center, on the floor.
- ``laser``: the lidar, 0.020 m ahead of and 0.131 m above ``base_link``, turned 180° about z.
- ``oak_link``: the camera's frame, 0.024 m behind ``base_link`` and 0.188 m above it.
- ``imu_link``: the IMU's frame, near the right side.
- ``fl_wheel_link``: the front left wheel. It turns, so it is dynamic.
- ``logical_camera_link``: the logical camera, 0.12 m ahead of and 0.20 m above ``base_link``.

To start the simulation with RViz, so you can see the frames in RViz yourself:

.. code-block:: bash

   ros2 launch gp2_bringup gp2_sim.launch.py rviz:=true

The ROSbot's RViz configuration opens with the fixed frame ``odom``, the robot model and its frames (the TF display).

Where the ROSbot's Frames Come From
"""""""""""""""""""""""""""""""""""

The robot's maker wrote down where each part of the ROSbot sits. Each part has a frame, so software can use what each sensor measures.

.. list-table::
   :header-rows: 1
   :widths: 24 76

   * - Question
     - Answer
   * - **Who wrote them?**
     - Husarion, the ROSbot's maker, in URDF files (Unified Robot Description Format). Each rigid part is a link with its own frame. Each joint says where a link sits in its parent.
   * - **Who publishes them?**
     - ``robot_state_publisher`` reads the URDF and the wheel angles (on ``/joint_states``), and publishes the transforms. Two come from elsewhere: ``odom`` to ``base_link`` (the ``ekf``) and ``logical_camera_link`` (the course's logical camera).
   * - **Why so many?**
     - A sensor measures from where it sits: the scan in ``laser``, the IMU in ``imu_link``, the image in a camera frame. Software needs each one to bring a measurement into ``base_link`` or ``odom``.
   * - **Do they build the robot?**
     - The real ROSbot came first, and the URDF describes it. Gazebo builds the simulated ROSbot from it, and RViz draws the model.

The Frame Tree
^^^^^^^^^^^^^^

The frames form a tree. Each frame has one parent, and a transform says where the frame is in its parent.

Transform
"""""""""

.. admonition:: Transform
   :class: tip

   Where one frame, the child, is in another frame, the parent: a translation and a rotation.

.. figure:: /_static/images/l13/transform_parent_child.png
   :width: 60%
   :alt: A top view on a grid. A parent frame has a red x axis pointing right and a green y axis pointing up. A child frame, up and to the right of it, has its axes turned to the left by about 40 degrees. An orange arrow goes from the parent's origin to the child's origin.

   A child frame in a parent frame. The orange arrow goes from the parent's origin to the child's.

The arrow goes from the parent's origin to the child's. The translation is the arrow, and the rotation turns the child's axes. The figure shows the start values of the interactive slide: a translation of (2.00, 0.80, 0) m and a rotation of 40° about :math:`z`. The quaternion of that rotation is (0, 0, 0.342, 0.940). In the interactive slides, three sliders change the translation :math:`x` (1 to 3 m), the translation :math:`y` (-1 to 1 m) and the rotation (-180° to 180°).

tf2
"""

.. admonition:: tf2
   :class: tip

   "The transform library, which lets the user keep track of multiple coordinate frames over time" [3]_.

- It "maintains the relationship between coordinate frames in a tree structure buffered in time": the tree of the next part, with each transform kept for 10 s by default.
- It answers questions such as "What is the current pose of the base frame in the map frame?" On the ROSbot: where is ``laser`` in ``odom`` now, or where was ``base_link`` 0.1 s ago?
- It is a library, not a node. Each node that needs transforms keeps its own tf2 buffer, filled from ``/tf`` and ``/tf_static``.
- The root, ``odom``, has no parent, and no frame ever has two (see "Two Parents for One Frame" below).
- Every frame reaches the root through its parents. One that does not is in a second tree, and tf2 cannot connect two trees (see "Three Exceptions, Three Causes" below).

One Parent per Frame
""""""""""""""""""""

Each frame below the root has a pose in its parent. A blue frame never moves there, and an orange one does.

.. figure:: /_static/images/l13/frame_tree_all.png
   :width: 100%
   :alt: The frame tree of the course simulation drawn as rounded boxes joined by lines. odom is at the top. Under it is base_link, in orange, with logical_camera_link beside it. Under base_link is body_link, with camera_mount_link beside it. Under body_link, in a column on the left, are the four wheel frames fl_wheel_link, fr_wheel_link, rl_wheel_link and rr_wheel_link, in orange, then cover_link, rplidar_link and laser. In a column in the middle are fl_range, fr_range, rl_range, rr_range and imu_link. Under camera_mount_link on the right is oak_link, with the OAK camera's frames under it, among them oak_rgb_camera_frame and oak_rgb_camera_optical_frame.

   The frame tree of the course simulation, with 26 frames. Orange frames move in their parent, and blue frames never do.

The tree has all 26 frames of the simulation. ``odom`` is at the top, and ``base_link`` is under it, then ``body_link`` and ``logical_camera_link``. ``body_link`` has eleven children: the four wheels, the four range sensors, ``imu_link``, ``cover_link`` and ``camera_mount_link``. The lidar frames sit under ``cover_link`` (``rplidar_link``, then ``laser``) and the camera frames under ``camera_mount_link`` (``oak_link`` and the frames under it). The orange frames are ``base_link`` and the four wheels. The others never move in their parent.

The numbers of the static transforms are the simulation's, measured (``/tf_static``):

.. list-table::
   :header-rows: 1
   :widths: 30 30 40

   * - Frame
     - Parent
     - Position in the parent (m)
   * - ``body_link``
     - ``base_link``
     - (0, 0, 0.0425)
   * - ``cover_link``
     - ``body_link``
     - (0, 0, 0.0603)
   * - ``rplidar_link``
     - ``cover_link``
     - (0.02, 0, 0)
   * - ``laser``
     - ``rplidar_link``
     - (0, 0, 0.0285), turned 180° about :math:`z`
   * - ``camera_mount_link``
     - ``body_link``
     - (-0.0141, 0, 0.125)
   * - ``oak_link``
     - ``camera_mount_link``
     - (-0.01, 0, 0.02)
   * - ``imu_link``
     - ``body_link``
     - (0.003, -0.0495, 0.0433)
   * - ``logical_camera_link``
     - ``base_link``
     - (0.12, 0, 0.2)

In the interactive slides, you click a box to see its pose in its parent: the position (x, y, z) and the orientation (x, y, z, w). The orange boxes slowly pulse, because their transforms come again and again on ``/tf``, standing still or not. Play drives the ROSbot 0.8 m and turns it 90° to the left, and the wheels turn; four Plays close a square. The pose of ``base_link`` and of the wheels updates as the robot moves. A second click on another box shows the second frame in the first, and the path between them is lit.

.. figure:: /_static/images/l13/frame_tree_two_picks.png
   :width: 100%
   :alt: The frame tree again, with a thick green path from laser up through rplidar_link, cover_link and body_link, and down to imu_link. Both laser and imu_link have a light blue fill. Beside the tree is a small 3D view of the ROSbot with the axes of laser and imu_link. Below it, a card says imu_link in laser, and a table gives the position x 0.017, y 0.050, z -0.045 meters and the orientation x 0.00, y 0.00, z -1.00, w 0.00. Under the tree, a bar says laser T imu_link: 4 transforms, one per lit edge, with a button that shows the result.

   Two frames picked: ``laser`` first, then ``imu_link``. The pose of ``imu_link`` in ``laser`` is the product of the 4 transforms along the lit path.

Exactly one path joins any two frames: tf2 multiplies the transforms along it. For ``laser`` and ``imu_link``, the path has 4 edges, and the pose of ``imu_link`` in ``laser`` is (0.017, 0.050, -0.045) m, with the orientation (0, 0, -1, 0). In the interactive slides, a button shows the whole product, with one factor per lit edge. A step down the tree is the transform as stored, and a step up is its inverse.

Three Ways to See the Tree
""""""""""""""""""""""""""

Each tool draws the tree of the running simulation, so you can check the chains yourself:

.. list-table::
   :header-rows: 1
   :widths: 20 50 30

   * - Tool
     - What it does
     - Command
   * - ``view_frames``
     - Listens for 5 s, then writes the tree to a PDF in the current folder, with the rate of each transform (see "Draw the Running Tree with view_frames" below).
     - ``ros2 run tf2_tools view_frames``
   * - ``rqt_tf_tree``
     - Opens a window that draws the tree. Its refresh button draws it again from the transforms it has received.
     - ``ros2 run rqt_tf_tree rqt_tf_tree``
   * - RViz
     - Starts the simulation with RViz, whose TF display draws each frame in 3D, joined to its parent by a line (see "See the Frames in 3D with RViz" below).
     - ``ros2 launch gp2_bringup gp2_sim.launch.py rviz:=true``

Static and Dynamic Transforms
"""""""""""""""""""""""""""""

Some transforms never change. Others change while the robot moves.

.. figure:: /_static/images/l13/static_vs_dynamic.png
   :width: 100%
   :alt: Two cards side by side. The left card is blue, with a padlock, and is titled Static, never changes. It says: the child never moves in its parent; topic /tf_static; how often: once. The right card is orange, with two turning arrows, and is titled Dynamic, changes while the robot moves. It says: the child moves in its parent; topic /tf; how often: again and again, about 20 times a second for base_link, about 18 for the wheels (view_frames).

   Static and dynamic transforms.

Ask one question: can the child move in its parent? Use a static transform if it never can, and a dynamic one if it can.

The "about 20" and "about 18" are rates that ``view_frames`` measured in the simulation. The measured rates were 20.4 and 17.7 messages a second for ``base_link`` and a wheel with the simulation alone, and 20.2 and 16.7 with the four nodes of this lecture running. Later parts of the lecture say "about 17" for the wheels, as in the second run.

Two Topics Carry the Tree
"""""""""""""""""""""""""

There is no tree stored in one place. Nodes publish transforms, and every listener builds its own copy of the tree from two topics:

.. list-table::
   :header-rows: 1
   :widths: 19 25 34 22

   * - Topic
     - Type
     - Publishers here
     - Late listeners
   * - ``/tf_static``
     - ``tf2_msgs/msg/TFMessage``
     - ``robot_state_publisher``, ``logical_camera_frame``
     - Get the last message: durability transient local.
   * - ``/tf``
     - ``tf2_msgs/msg/TFMessage``
     - ``ekf`` (``base_link``), ``robot_state_publisher`` (the wheels)
     - Get only new messages: durability volatile.

A third publisher of ``/tf``, ``differential_drive_controller``, sends no transform here: its ``enable_odom_tf`` is false, so only ``ekf`` gives ``base_link`` a parent.

The odom Frame and /odometry/filtered
"""""""""""""""""""""""""""""""""""""

``odom`` is a frame, and ``/odometry/filtered`` is a topic. One node, ``ekf``, gives both their meaning.

.. figure:: /_static/images/l13/ekf_odom.png
   :width: 70%
   :alt: A diagram. Two boxes on the left, odometry/wheels and imu/data, under the label topics in, each have an arrow to a box in the middle named ekf. An arrow goes from ekf to a box on the right named /tf, with the text odom to base_link. A second arrow goes down from ekf to a large box named /odometry/filtered, with the text header.frame_id odom, child_frame_id base_link, pose, twist and their covariances.

   The ``ekf`` node sends one estimate twice.

- ``odom`` is the ``world_frame`` of ``ekf``: a frame fixed to the floor, at the robot's pose when ``ekf`` started. Right after the start (4.3 s), its message reads (0, 0).
- ``ekf`` fuses the wheels' odometry and the IMU, 20 times a second, into one estimate: where ``base_link`` is in ``odom``.
- It sends that estimate twice: as a message on ``/odometry/filtered``, with its velocity and uncertainty, and, because ``publish_tf`` is true, as the transform on ``/tf``, so tf2 can use it.

Print One Transform with tf2_echo
"""""""""""""""""""""""""""""""""

In a terminal, ask tf2 for the transform of ``laser`` in ``base_link``:

.. code-block:: bash

   ros2 run tf2_ros tf2_echo base_link laser

.. code-block:: text

   At time 0.0
   - Translation: [0.020, 0.000, 0.131]
   - Rotation: in Quaternion (xyzw) [0.000, 0.000, 1.000, 0.000]
   - Rotation: in RPY (radian) [0.000, -0.000, 3.142]
   - Rotation: in RPY (degree) [0.000, -0.000, 180.000]

- The first name is the **target** frame, the second the **source**. tf2 prints where the source is in the target.
- The lidar is 0.020 m ahead of ``base_link`` and 0.131 m above it.
- It is turned by 180° about :math:`z`: its :math:`x` axis points backward. A point ahead of the robot has a negative :math:`x` in ``laser``.
- "At time 0.0": the transform is static, so it has no time of its own.

Static Broadcasters
-------------------

The last section read the tree that the simulation publishes. The tree exists only while nodes publish its transforms. This section adds a frame of our own to that tree: a frame that never moves, a charging dock, so that any node can ask where the dock is.

The Message
^^^^^^^^^^^

A transform travels as one message type, for static and dynamic frames. This part reads its fields.

The TransformStamped Message
""""""""""""""""""""""""""""

A ``geometry_msgs/msg/TransformStamped``, from the package ``geometry_msgs``, carries one transform, from a parent frame to a child frame, at one time. This is its structure, from ``ros2 interface show --no-comments geometry_msgs/msg/TransformStamped``, measured on Jazzy:

.. code-block:: text

   std_msgs/Header header
   	builtin_interfaces/Time stamp
   		int32 sec
   		uint32 nanosec
   	string frame_id
   string child_frame_id
   Transform transform
   	Vector3 translation
   		float64 x
   		float64 y
   		float64 z
   	Quaternion rotation
   		float64 x 0
   		float64 y 0
   		float64 z 0
   		float64 w 1

.. figure:: /_static/images/l13/transformstamped.png
   :width: 100%
   :alt: On the left, a numbered list of five fields: 1 header.stamp, its time; 2 header.frame_id, the parent; 3 child_frame_id, the child; 4 transform.translation, where the child is, which is highlighted; 5 transform.rotation, how it is turned. On the right, a top view on a grid: the odom frame at the top, and the dock frame 2 m to its right and 2 m below it, with its x axis pointing up. An orange arrow goes from odom to dock. Under the grid, a note says (2, -2, 0): from the parent's origin, 2 m along its x and 2 m to its right.

   The five fields, with the translation picked. The figure's example is the dock of this section.

The example is a dock 2 m ahead of ``odom``'s origin and 2 m to its right, turned 90° to the left.

#. ``header.stamp``: its time. It comes from the node's clock. tf2 ignores it for a static frame, and it matters for a frame that moves.
#. ``header.frame_id``: the **parent**. It is the frame the numbers are measured in.
#. ``child_frame_id``: the **child**. It is the frame the message describes: its place in the parent.
#. ``transform.translation``: where the child is. Here (2, -2, 0): from the parent's origin, 2 m along its :math:`x` and 2 m to its right.
#. ``transform.rotation``: how it is turned. Here (0, 0, 0.707, 0.707): the child's axes are turned by 90° to the left.

In the interactive slides, you click a field and the drawing marks it.

Static or Dynamic Broadcaster
"""""""""""""""""""""""""""""

Can the child move in its parent? The answer picks the broadcaster:

.. list-table::
   :header-rows: 1
   :widths: 34 16 50

   * - Parent to child
     - Type
     - Why
   * - ``base_link`` to ``laser``
     - **Static**
     - The lidar is fixed to the robot.
   * - ``odom`` to ``base_link``
     - **Dynamic**
     - The robot drives.
   * - ``odom`` to ``dock``
     - **Static**
     - A dock is fixed to the floor.
   * - ``base_link`` to ``pan_link``
     - **Dynamic**
     - A mount that turns (see Dynamic Broadcasters).

Write a Static Broadcaster
^^^^^^^^^^^^^^^^^^^^^^^^^^

A static frame needs one message, sent once. This part writes the node that sends it.

Coding the Dock Frame Together
""""""""""""""""""""""""""""""

Publish one frame, ``dock``, under ``odom``: a charging dock 2 m ahead of the robot's start and 2 m to its right, facing north.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - ``dock_frame_node.hpp``, ``dock_frame_node.cpp``, ``dock_frame_main.cpp``
   * - Node
     - ``dock_frame_node``
   * - Executable
     - ``dock_frame_exe``

- The node needs two new dependencies: ``tf2_ros`` (the broadcasters) and ``tf2_geometry_msgs`` (which converts a ``tf2`` quaternion into a message). Both ``package.xml`` and ``CMakeLists.txt`` must list them (see the next part).
- The dock's numbers are chosen for this example. The building has no dock.

The Dependencies, in Both Files
"""""""""""""""""""""""""""""""

A package is used only if both files name it: ``package.xml`` for ``rosdep`` and the build order, ``CMakeLists.txt`` for the compiler.

.. code-block:: xml
   :caption: package.xml, lines 12 to 17
   :linenos:
   :lineno-start: 12

     <depend>rclcpp</depend>
     <depend>geometry_msgs</depend>
     <depend>sensor_msgs</depend>
     <depend>tf2</depend>
     <depend>tf2_ros</depend>
     <depend>tf2_geometry_msgs</depend>

.. code-block:: cmake
   :caption: CMakeLists.txt, lines 50 to 54
   :linenos:
   :lineno-start: 50

   # Broadcasts the frame dock, which never moves.
   add_executable(dock_frame_exe
     src/dock_frame_main.cpp src/dock_frame_node.cpp)
   ament_target_dependencies(dock_frame_exe
     rclcpp geometry_msgs tf2 tf2_ros tf2_geometry_msgs)

In the interactive slides, you hover or click each ``package.xml`` line to see why the package needs it:

.. list-table::
   :header-rows: 1
   :widths: 22 78

   * - Package
     - Why ``l13_rosbot`` needs it
   * - ``rclcpp``
     - The ROS 2 C++ library: ``rclcpp::Node``, timers, publishers and subscriptions. Every node in ``l13_rosbot`` is an ``rclcpp::Node``.
   * - ``geometry_msgs``
     - Message types for geometry. A broadcaster sends a ``geometry_msgs::msg::TransformStamped``. ``nearest_point_node`` also builds a ``PointStamped``, a point with its frame.
   * - ``sensor_msgs``
     - Message types for sensors. ``nearest_point_node`` subscribes to the lidar's ``sensor_msgs::msg::LaserScan``. ``dock_frame_node`` does not use it, so its line in ``CMakeLists.txt`` leaves it out.
   * - ``tf2``
     - The core frames library, with no ROS in it. ``dock_frame_node`` turns the dock's yaw into a ``tf2::Quaternion`` with ``setRPY``. The listeners catch ``tf2::TransformException``.
   * - ``tf2_ros``
     - tf2 for ROS: the classes that send and receive transforms. ``dock_frame_node`` uses ``tf2_ros::StaticTransformBroadcaster``. Later nodes use ``TransformBroadcaster``, ``Buffer`` and ``TransformListener``.
   * - ``tf2_geometry_msgs``
     - Converts between tf2 types and messages. ``dock_frame_node`` calls ``tf2::toMsg`` to turn its ``tf2::Quaternion`` into the message's rotation. ``nearest_point_node`` needs it to transform a ``PointStamped`` with ``buffer_.transform``.

The Broadcaster Is a Member
"""""""""""""""""""""""""""

``tf2_ros::StaticTransformBroadcaster`` publishes on ``/tf_static``. The node owns one and sends once:

.. code-block:: cpp
   :caption: include/l13_rosbot/dock_frame_node.hpp, lines 10 to 20
   :linenos:
   :lineno-start: 10
   :emphasize-lines: 4, 5, 10

   class DockFrameNode : public rclcpp::Node {
     public:
       DockFrameNode()
           : rclcpp::Node{"dock_frame_node"}, static_broadcaster_{this} {
           broadcast_dock_frame();
       }

     private:
       void broadcast_dock_frame();
       tf2_ros::StaticTransformBroadcaster static_broadcaster_;
   };

- Line 13: the broadcaster is built with ``this``, the node that publishes.
- Line 14: ``broadcast_dock_frame`` is called once, because the dock never moves.
- Line 19: the broadcaster is a data member, so it lives as long as the node.

Fill the Message, Then Send It
""""""""""""""""""""""""""""""

The listing is ``src/dock_frame_node.cpp``. The numbers come from constants at the top of the file, ``dock_x_m`` (2.0), ``dock_y_m`` (-2.0) and ``dock_yaw_rad`` (:math:`\pi/2`), chosen for this example.

.. code-block:: cpp
   :caption: src/dock_frame_node.cpp, lines 19 to 29
   :linenos:
   :lineno-start: 19
   :emphasize-lines: 2-3, 4-5, 6-7, 8-10, 11

   void DockFrameNode::broadcast_dock_frame() {
       geometry_msgs::msg::TransformStamped transform{};
       transform.header.stamp = now();
       transform.header.frame_id = "odom"; // the parent
       transform.child_frame_id = "dock";  // the child
       transform.transform.translation.x = dock_x_m;
       transform.transform.translation.y = dock_y_m;
       tf2::Quaternion rotation{};
       rotation.setRPY(0.0, 0.0, dock_yaw_rad); // roll, pitch, yaw
       transform.transform.rotation = tf2::toMsg(rotation);
       static_broadcaster_.sendTransform(transform);

#. Lines 20 and 21: a message, and its time.
#. Lines 22 and 23: the parent and the child.
#. Lines 24 and 25: the translation, in meters.
#. Lines 26 to 28: the rotation, as three angles, then a quaternion.
#. Line 29: send it, once.

Run It, and Check the Frame
"""""""""""""""""""""""""""

Start the simulation, then the node, then ask tf2 for the new frame:

.. code-block:: bash

   ros2 run l13_rosbot dock_frame_exe \
     --ros-args -p use_sim_time:=true

.. code-block:: text

   static frame dock in odom: x 2 m, y -2 m,
   yaw 1.5708 rad

.. code-block:: bash

   ros2 run tf2_ros tf2_echo odom dock

.. code-block:: text

   At time 0.0
   - Translation: [2.000, -2.000, 0.000]
   - Rotation: in Quaternion (xyzw)
     [0.000, 0.000, 0.707, 0.707]
   - Rotation: in RPY (degree)
     [0.000, -0.000, 90.000]

- The node's log line and ``tf2_echo`` agree: 2 m, -2 m, 90°.
- The printed quaternion is (0, 0, 0.707, 0.707), that is :math:`\sin 45°` and :math:`\cos 45°`: a turn by 90° about :math:`z`.
- "At time 0.0" again: the frame is static.
- The frame is now part of the tree: ``tf2_echo base_link dock`` works too, without any new code.

Static Frames Wait for Late Listeners
"""""""""""""""""""""""""""""""""""""

A node that starts after the broadcaster still gets a static frame, as long as the broadcaster runs. Three cases were measured in the simulation. Each figure shows two time lines: when the dock node runs and when the listener runs.

#. **The listener starts first**, then the dock node.

   .. figure:: /_static/images/l13/late_listener_1.png
      :width: 70%
      :alt: Two horizontal time lines. The upper one, dock node, has an orange bar that starts a little after the left edge and runs to the right. The lower one, listener, has a teal bar that starts at the left edge and runs to the right. A black line under both, starting where the dock node starts, is labeled: the listener has the dock.

      The listener starts first.

   .. code-block:: text

      no transform yet: "dock" passed to
      lookupTransform argument source_frame
      does not exist.
      dock in base_link: x 2.00 m, y -2.00 m

   The listener warns every second, then finds the dock as soon as the node sends it. It needs no restart.

#. **The dock node runs**, then a listener starts.

   .. figure:: /_static/images/l13/late_listener_2.png
      :width: 70%
      :alt: Two horizontal time lines. The upper one, dock node, has an orange bar that runs almost the whole width. The lower one, listener, has a teal bar that starts about a third of the way along and runs to the right. A black line under the listener's bar is labeled: the listener has the dock.

      The listener starts after the dock node.

   .. code-block:: text

      no transform yet: Could not find a
      connection between 'base_link' and 'dock' ...
      dock in base_link: x 2.00 m, y -2.00 m

   The dock was sent once, before the listener started. The listener still gets it: ``/tf_static`` keeps the last message.

#. **The dock node is stopped**, then a listener starts.

   .. figure:: /_static/images/l13/late_listener_3.png
      :width: 70%
      :alt: Two horizontal time lines. The upper one, dock node, has a short orange bar at the left that ends about a third of the way along. The lower one, listener, has a teal bar that starts after the orange bar ends and runs to the right. There is no black line, and the label says: the listener never gets the dock.

      The listener starts after the dock node has stopped.

   .. code-block:: text

      no transform yet: "dock" passed to
      lookupTransform argument source_frame
      does not exist.
      (repeated, after two start-up warnings)

   When the node stops, its last message goes with it. A listener that starts later has no dock.

From the Command Line
^^^^^^^^^^^^^^^^^^^^^

A frame that is only numbers does not need a node of your own. tf2 ships one that does the same job.

The Same Dock from a Terminal
"""""""""""""""""""""""""""""

One command publishes the dock frame. It keeps running: the frame lasts as long as the command does.

.. code-block:: bash

   ros2 run tf2_ros static_transform_publisher \
     --x 2.0 --y -2.0 --yaw 1.5708 \
     --frame-id odom --child-frame-id dock

.. code-block:: text

   translation: ('2.000000', '-2.000000', '0.000000')
   rotation: ('0.000000', '0.000000', '0.707108', '0.707105')
   from 'odom' to 'dock'

- The parent is ``--frame-id``, the child ``--child-frame-id``. An option you leave out is 0.
- Use it to try a frame, or for a fixed sensor in a launch file. ``gp2_sim.launch.py`` does this for ``logical_camera_link``.
- Write a node when the numbers come from somewhere else, such as a parameter or a computation.

Dynamic Broadcasters
--------------------

The dock of the last section never moves, so one message was enough. The same message type describes a frame that moves. This section writes a node that sends the transform again and again, for a camera mount that turns left and right.

A Frame That Moves
^^^^^^^^^^^^^^^^^^

The simulation already moves two kinds of frames. This part adds one that we control.

The ROSbot Already Broadcasts What Moves
""""""""""""""""""""""""""""""""""""""""

Nothing to write for these: the simulation's nodes send them on ``/tf``.

.. list-table::
   :header-rows: 1
   :widths: 36 26 38

   * - Transform
     - Sent by
     - Rate (``view_frames``)
   * - ``odom`` to ``base_link``
     - ``ekf``
     - about 20 messages a second
   * - ``body_link`` to each wheel
     - ``robot_state_publisher``
     - about 17 messages a second, for each of the 4 wheels

A second node that sends ``base_link`` under another parent would break the tree, so our new frame goes **under** ``base_link``.

A Mount That Turns Left and Right
"""""""""""""""""""""""""""""""""

A frame ``pan_link``, 0.25 m above ``base_link``, turning in time. The numbers are chosen for this example: the ROSbot has no such mount.

.. figure:: /_static/images/l13/pan_mount.png
   :width: 100%
   :alt: On the left, a 3D view of the ROSbot as a see-through model, with the axes of base_link on the robot and the axes of pan_link above it, turned to the left. On the right, three sliders: time t at 2.0 s, amplitude at 60 degrees and period at 8 s. Below them, a box shows yaw = A sin(2 pi t / T), yaw = 60.0 degrees and q = (0, 0, 0.500, 0.866).

   ``pan_link`` at time 2 s, with an amplitude of 60° and a period of 8 s.

The yaw of ``pan_link`` in ``base_link`` follows

.. math::

   \text{yaw} = A \sin\frac{2\pi t}{T}

where :math:`A` is the amplitude and :math:`T` the period. The node uses :math:`A = 60°` and :math:`T = 8` s. At :math:`t = 2` s, the yaw is 60.0° and the quaternion is (0, 0, 0.500, 0.866). In the interactive slides, three sliders change the time, the amplitude (10° to 90°) and the period (2 to 16 s), and Play runs the time forward.

Write a Dynamic Broadcaster
^^^^^^^^^^^^^^^^^^^^^^^^^^^

The node sends a new transform 20 times a second, each with its own time.

Coding the Turning Mount Together
"""""""""""""""""""""""""""""""""

Publish ``pan_link`` under ``base_link``, 20 times a second.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - ``pan_frame_node.hpp``, ``pan_frame_node.cpp``, ``pan_frame_main.cpp``
   * - Node
     - ``pan_frame_node``
   * - Executable
     - ``pan_frame_exe``

- Nothing new in ``package.xml``: the same packages as the dock.
- The timer uses ``create_timer``, so it follows the simulation's clock, as the controllers' timers do.

The Header of the Turning Mount
"""""""""""""""""""""""""""""""

Two differences from the dock's header: another broadcaster type, and a timer.

.. code-block:: cpp
   :caption: include/l13_rosbot/pan_frame_node.hpp, lines 16 to 26
   :linenos:
   :lineno-start: 16
   :emphasize-lines: 2, 3-5, 10

       PanFrameNode()
           : rclcpp::Node{"pan_frame_node"}, broadcaster_{this},
             timer_{create_timer(
                 std::chrono::milliseconds{50},
                 std::bind(&PanFrameNode::broadcast_pan_frame, this))} {
       }

     private:
       void broadcast_pan_frame();
       tf2_ros::TransformBroadcaster broadcaster_;
       rclcpp::TimerBase::SharedPtr timer_;

- Line 25: the broadcaster is a ``tf2_ros::TransformBroadcaster``. It sends on ``/tf``.
- Lines 18 to 20: the timer fires every 50 ms, which is 20 times a second.
- Line 17: the broadcaster is built with ``this``, the node.

One Clock Reading per Transform
"""""""""""""""""""""""""""""""

.. code-block:: cpp
   :caption: src/pan_frame_node.cpp, lines 19 to 33
   :linenos:
   :lineno-start: 19
   :emphasize-lines: 2, 3-5, 7-9, 10-14

   void PanFrameNode::broadcast_pan_frame() {
       const rclcpp::Time stamp{now()}; // one reading of the clock
       const double cycles{stamp.seconds() / period_s};
       const double angle_rad{
           amplitude_rad * std::sin(2.0 * std::numbers::pi * cycles)};
       geometry_msgs::msg::TransformStamped transform{};
       transform.header.stamp = stamp;
       transform.header.frame_id = "base_link"; // the parent
       transform.child_frame_id = "pan_link";   // the child
       transform.transform.translation.z = height_m;
       tf2::Quaternion rotation{};
       rotation.setRPY(0.0, 0.0, angle_rad); // roll, pitch, yaw
       transform.transform.rotation = tf2::toMsg(rotation);
       broadcaster_.sendTransform(transform);
   }

The constants at the top of the file are ``amplitude_rad`` (:math:`\pi/3`, which is 60°), ``period_s`` (8.0) and ``height_m`` (0.25), chosen for this example.

#. Line 20: one clock reading. The angle and the stamp both use it, so they agree.
#. Lines 21 to 23: the angle, now.
#. Lines 25 to 27: the stamp, the parent and the child.
#. Lines 28 to 32: the height, the turn, and the send.

Static Against Dynamic, in Code
"""""""""""""""""""""""""""""""

The two nodes differ in four ways:

.. list-table::
   :header-rows: 1
   :widths: 26 37 37

   * -
     - Static: the dock
     - Dynamic: the mount
   * - Broadcaster
     - ``StaticTransformBroadcaster``
     - ``TransformBroadcaster``
   * - When it sends
     - once, in the constructor
     - every 50 ms, in a timer callback
   * - Topic
     - ``/tf_static``
     - ``/tf``
   * - Stamp
     - one time, not used by a static lookup
     - the time of each transform

Run It, and Watch pan_link Turn
"""""""""""""""""""""""""""""""

Start the node, then ask tf2 for the frame:

.. code-block:: bash

   ros2 run l13_rosbot pan_frame_exe \
     --ros-args -p use_sim_time:=true
   ros2 run tf2_ros tf2_echo base_link pan_link

.. code-block:: text

   At time 105.552000000
   - Translation: [0.000, 0.000, 0.250]
   - Rotation: in RPY (degree) [0.000, -0.000, 56.324]

Reading the clock: 105.552 s is 13.194 cycles of 8 s, and :math:`60° \sin(2\pi \times 13.194) = 56.32°`.

- The formula, with the time tf2 printed, gives the printed yaw: 56.3°.
- The node sends 20 times a second, and ``ros2 topic hz /tf`` counts about 55 messages a second: the mount's, the ``ekf``'s and the wheels' together.
- A chain works at once: ``tf2_echo odom pan_link`` turns and moves with the robot.

When the Broadcaster Stops
""""""""""""""""""""""""""

A dynamic frame needs its node. Stop it, and two things happen, depending on who asks.

**A listener that was running** prints the last transform with the same time, again and again. Nothing warns you:

.. code-block:: text

   At time 231.852000000
   - Translation: [1.680, 0.000, 0.250]
   At time 231.852000000
   - Translation: [1.680, 0.000, 0.250]

**A listener that starts later** gets nothing:

.. code-block:: text

   Invalid frame ID "pan_link"
   passed to canTransform argument
   source_frame - frame does not exist

``/tf`` keeps no old messages for late listeners, unlike ``/tf_static``.

.. admonition:: Check the time
   :class: warning

   Check the **time** that a lookup returns: a transform that stopped changing can look right.

Listening for Transforms
------------------------

The last two sections wrote to the tree. Broadcasters write it, and a listener reads it. This section asks where one frame is in another, and moves a point from one frame to another.

Look Up a Transform
^^^^^^^^^^^^^^^^^^^

A listener keeps a buffer of recent transforms. You ask the buffer for the transform between two frames at one time.

.. admonition:: Buffer and transform listener
   :class: tip

   The **buffer** stores the transforms that arrive. By default it keeps 10 s of them. The **transform listener** subscribes to ``/tf`` and ``/tf_static`` and fills the buffer.

- The buffer answers one question: ``lookupTransform(target, source, time)``.
- It walks the one path between the two frames and multiplies the transforms on it, at that time.
- Between two received transforms, it interpolates. Outside the times it holds, it refuses.
- Your node never needs the robot's dimensions: they are in the tree.

Ask for ``laser`` in ``odom``, and tf2 uses every frame in between. You never multiply the transforms yourself.

Which Times the Buffer Can Answer
"""""""""""""""""""""""""""""""""

A listener that has run for more than 10 s holds the transforms of the last 10 s.

.. figure:: /_static/images/l13/buffer_times.png
   :width: 100%
   :alt: A time line. A light teal band, labeled transforms the buffer holds, runs from 10 s ago on the left to newest on the right, with a row of teal dots inside it. A black vertical line labeled asked, with a check mark, stands inside the band, about 4 s before the newest end.

   A time asked for 4 s before the newest transform. It is inside the buffer.

The simulation sends 20 transforms a second, so 10 s hold about 200. The drawing shows one dot for every 10. In the interactive slides, a slider moves the time asked, from 13 s before the newest transform to 2 s after it. Three cases follow:

- **Inside the buffer** (for example 4.00 s ago): OK. tf2 takes the transforms just before and just after, and interpolates between them: a transform part way from one to the other.
- **Before the oldest transform** (for example 12 s ago, 2.00 s before the oldest): extrapolation into the past. tf2 refuses: it does not guess.
- **After the newest transform** (for example 1 s after it): extrapolation into the future. tf2 refuses, or waits if you gave a timeout.

Target Frame and Source Frame
"""""""""""""""""""""""""""""

``lookupTransform(target, source, time)`` says where the source is, in the target. Swapping the two gives the inverse transform.

.. figure:: /_static/images/l13/target_source.png
   :width: 60%
   :alt: A top view of a grid with the hall's wall as a gray bar along the top edge. The ROSbot stands in the middle, with its red x axis pointing a little to the left of straight up and its green y axis pointing left. The dock frame is below it, with its x axis pointing up and its y axis pointing left. An orange arrow goes from the robot's origin to the dock's origin.

   ``lookupTransform("base_link", "dock", ...)``: the arrow goes from the target, ``base_link``, to the source, ``dock``.

The robot is at (1.68, 0) m in ``odom``, and the dock is at (2, -2) m. The numbers are measured along the **target's** axes:

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - Call
     - (x, y) in m
     - Yaw
   * - ``lookupTransform("base_link", "dock", ...)``
     - (-1.89, -0.74)
     - 12.3° (the dock in ``base_link``)
   * - ``lookupTransform("dock", "base_link", ...)``
     - (2.00, 0.32)
     - -12.3° (``base_link`` in the dock)

The robot faces almost north (77.7°). The dock is behind it, so :math:`x` is negative in ``base_link``. In the interactive slides, two buttons switch between the two calls.

Coding the Dock Listener Together
"""""""""""""""""""""""""""""""""

Ask tf2 every second where ``dock`` is, as the robot sees it.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - ``dock_listener_node.hpp``, ``dock_listener_node.cpp``, ``dock_listener_main.cpp``
   * - Node
     - ``dock_listener_node``
   * - Executable
     - ``dock_listener_exe``

- The node knows two names, ``base_link`` and ``dock``. It does not know the dock's numbers, nor the robot's pose.
- The broadcasters of the last sections must run in other terminals.

A Buffer First, Then a Listener
"""""""""""""""""""""""""""""""

Two data members, in this order: the listener is built from the buffer.

.. code-block:: cpp
   :caption: include/l13_rosbot/dock_listener_node.hpp, lines 16 to 28
   :linenos:
   :lineno-start: 16
   :emphasize-lines: 2-6, 10, 11

       DockListenerNode()
           : rclcpp::Node{"dock_listener_node"}, buffer_{get_clock()},
             listener_{buffer_},
             timer_{create_timer(
                 std::chrono::seconds{1},
                 std::bind(&DockListenerNode::look_up_dock, this))} {}

     private:
       void look_up_dock();
       tf2_ros::Buffer buffer_;              // keeps the transforms
       tf2_ros::TransformListener listener_; // fills the buffer
       rclcpp::TimerBase::SharedPtr timer_;
   };

- Lines 17 and 25: the buffer, on the node's clock.
- Lines 18 and 26: the listener fills the buffer.
- Lines 19 to 21: ask every second.

The Lookup, and When It Fails
"""""""""""""""""""""""""""""

.. code-block:: cpp
   :caption: src/dock_listener_node.cpp, lines 12 to 27
   :linenos:
   :lineno-start: 12

       try {
           transform = buffer_.lookupTransform(
               "base_link",          // target frame
               "dock",               // source frame
               tf2::TimePointZero);  // the latest time both have
       } catch (const tf2::TransformException &error) {
           RCLCPP_WARN_STREAM(get_logger(),
                              "no transform yet: " << error.what());
           return; // try again in 1 s
       }
       RCLCPP_INFO_STREAM(
           get_logger(),
           "dock in base_link: x "
               << std::fixed << std::setprecision(2)
               << transform.transform.translation.x << " m, y "
               << transform.transform.translation.y << " m");

- Lines 13 to 16: the target, the source and the time.
- Lines 12 and 17 to 21: no transform means a warning, and the node tries again in 1 s.
- Lines 22 to 27: log where the dock is.

A Missing Frame, Then the Dock
""""""""""""""""""""""""""""""

Start the listener first. The dock node starts 5 s later:

.. code-block:: text

   no transform yet: "dock" passed to lookupTransform
   argument source_frame does not exist.
   dock in base_link: x 2.00 m, y -2.00 m
   dock in base_link: x 2.00 m, y -2.00 m

- The node keeps running: the exception is caught, and the next second asks again.
- The robot stands at its start, facing east, so (2, -2) in ``base_link`` is the dock's place in ``odom``.
- The first message is folded here. The terminal prints it on one line.
- After the robot drove to (1.68, 0) and turned to 77.7°, the same node printed ``x -1.89 m, y -0.74 m``.

Which Time to Ask For
"""""""""""""""""""""

Two choices cover most nodes:

.. list-table::
   :header-rows: 1
   :widths: 26 38 36

   * - Ask for
     - Use it when
     - Cost
   * - ``tf2::TimePointZero``, the latest
     - You want the current place of a frame, such as the dock.
     - The answer can be a little old. It never waits.
   * - the message's own ``header.stamp``
     - You have data from a sensor and want the robot's pose when the data was taken.
     - The transform of that time may not be there yet: wait, or drop the data.

For a moving robot, a sensor's data belongs to its own time: use its stamp.

One Clock for All Nodes
"""""""""""""""""""""""

A node without ``use_sim_time`` stamps its transforms with the computer's clock. The rest of the tree is on Gazebo's clock:

.. code-block:: text

   Lookup would require extrapolation into the past.
   Requested time 125.048000 but the earliest data is at time 1795584125.858243,
   when looking up transform from frame [pan_link]

- The simulation asks for 125 s. The wrong node's data starts 1.8 billion seconds later: 1795584125 s is a date, 25 November 2026.
- The message names the frame, ``pan_link``: its broadcaster ran without ``use_sim_time``.
- Set it for every node of one simulation, as ``l13_launch.py`` does for our four.

Use a Transform
^^^^^^^^^^^^^^^

A lookup says where a frame is. Most often you want to move a point that you already have, such as a lidar return.

Moving a Point by Hand
""""""""""""""""""""""

The lidar sees a point at (-1.82, -0.58) m in ``laser``. Follow it up the tree to ``odom``.

.. figure:: /_static/images/l13/point_chain.png
   :width: 60%
   :alt: A top view of the hall on a grid, with a gray wall bar along the top edge. The odom frame is at the left, with its red x axis pointing right and its green y axis pointing up. The ROSbot stands to the right of it, a little to the right of the middle. A red dashed line goes from the robot straight up to an orange point on the wall.

   The point in ``odom``: on the wall, 1.95 m from the ``odom`` origin along :math:`y`.

#. **In** ``laser``: the lidar's own numbers, (-1.82, -0.58, 0.00) m.
#. **To** ``base_link``: turn 180°, add (0.020, 0, 0.131). The point is at (1.84, 0.58, 0.13) m.
#. **To** ``odom``: turn 77.7°, add (1.680, 0, 0). The point is at (1.50, 1.92, 0.13) m.

The wall's face is at y = 1.95 m. In the interactive slides, you click each step and the page shows the numbers.

Coding the Nearest Point Together
"""""""""""""""""""""""""""""""""

Take the nearest return of each scan and move it from ``laser`` to ``odom``.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - ``nearest_point_node.hpp``, ``nearest_point_node.cpp``, ``nearest_point_main.cpp``
   * - Node
     - ``nearest_point_node``
   * - Executable
     - ``nearest_point_exe``

- The node subscribes to ``/scan``. It never adds 0.020 or 180°: tf2 knows where the lidar is.
- The lidar also sees parts of the robot: 22 of 3000 beams return 0.05 to 0.083 m. The node skips returns closer than 0.3 m.

Step 1: Find the Nearest Return
"""""""""""""""""""""""""""""""

.. code-block:: cpp
   :caption: src/nearest_point_node.cpp, lines 24 to 37
   :linenos:
   :lineno-start: 24
   :emphasize-lines: 5-6, 7-9, 12-14

       double nearest_m{std::numeric_limits<double>::infinity()};
       double angle_rad{0.0};
       for (std::size_t i{0}; i < scan.ranges.size(); ++i) {
           const double range_m{scan.ranges[i]};
           if (std::isfinite(range_m) && range_m > robot_reach_m &&
               range_m < nearest_m) {
               nearest_m = range_m;
               angle_rad = scan.angle_min +
                           static_cast<double>(i) * scan.angle_increment;
           }
       }
       if (!std::isfinite(nearest_m)) {
           return; // no return in this scan
       }

- Lines 28 and 29: skip ``inf`` and the robot itself.
- Lines 30 to 32: keep the angle of the beam.
- Lines 35 to 37: no return means no point.

Step 2: Move the Point to odom
""""""""""""""""""""""""""""""

.. code-block:: cpp
   :caption: src/nearest_point_node.cpp, lines 39 to 46
   :linenos:
   :lineno-start: 39
   :emphasize-lines: 2, 3-4, 7-8

       geometry_msgs::msg::PointStamped in_laser{};
       in_laser.header = scan.header; // frame laser, the scan's stamp
       in_laser.point.x = nearest_m * std::cos(angle_rad);
       in_laser.point.y = nearest_m * std::sin(angle_rad);
       try {
           // Wait at most 0.1 s for the robot's pose at that time.
           const auto in_odom{buffer_.transform(
               in_laser, "odom", tf2::durationFromSec(0.1))};

- Line 40: the frame and the stamp of the scan.
- Lines 41 and 42: the point, from its range and angle.
- Lines 45 and 46: the target is ``odom``, and the call waits at most 0.1 s.

The point's header says which frame it is in. If the header names the wrong frame, tf2 moves it from the wrong place, with no error.

Right Frame, Wrong Frame
""""""""""""""""""""""""

The same scan point, at (-1.82, -0.58), moved to ``odom`` with the frame's name right or wrong.

- **Right: the header says** ``laser``. The point in ``odom`` is (1.50, 1.92) m. It is on the wall: its face is at y = 1.95 m (the figure of the previous part).
- **Wrong: the header says** ``base_link``. The point is in the empty hall: no wall stands there. tf2 raises no error, because the frame exists.

.. figure:: /_static/images/l13/wrong_frame.png
   :width: 60%
   :alt: A top view of the hall on a grid, with a gray wall bar along the top edge. The ROSbot stands in the upper middle, with its red x axis pointing a little to the right of straight up and its green y axis pointing left, and the label base_link beside it. A red dashed line goes from the robot straight down to an orange point near the bottom of the grid. A circled cross is next to the point.

   The wrong case: the header names ``base_link``. The point lands in the empty hall.

In the interactive slides, two buttons switch between the right and the wrong case.

KDL Frames
^^^^^^^^^^

tf2 multiplied the transforms for the listener. KDL, a library of frames, lets a node do that multiplication itself, with transforms it gets without a listener.

A KDL Frame Is a Transform
""""""""""""""""""""""""""

KDL, the Kinematics and Dynamics Library, stores a transform as a ``KDL::Frame`` and multiplies frames in your code.

- A ``KDL::Frame`` holds ``M``, a ``KDL::Rotation``, and ``p``, a ``KDL::Vector``: the rotation and the translation of a transform.
- Frame times frame chains two transforms: ``odom`` to ``base_link``, times ``base_link`` to ``laser``, gives ``odom`` to ``laser``.
- Frame times vector moves a point: ``odom`` to ``laser``, times a point in ``laser``, gives the point in ``odom``.

The two transforms can come without a listener: ``base_link`` to ``laser`` from the robot's URDF, and ``odom`` to ``base_link`` from the ``ekf``'s ``/odometry/filtered``.

Coding the KDL Point Together
"""""""""""""""""""""""""""""

Do the job of ``nearest_point_node`` with no tf2 at all: KDL frames, multiplied in the node.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - ``kdl_point_node.hpp``, ``kdl_point_node.cpp``, ``kdl_point_main.cpp``
   * - Node
     - ``kdl_point_node``
   * - Executable
     - ``kdl_point_exe``

The node has three subscriptions: ``/robot_description`` (the URDF, sent once), ``/odometry/filtered`` (``base_link`` in ``odom``) and ``/scan``.

Step 1: The URDF Becomes a Chain
""""""""""""""""""""""""""""""""

.. code-block:: cpp
   :caption: src/kdl_point_node.cpp, lines 28 to 39
   :linenos:
   :lineno-start: 28

       // The URDF text becomes a tree of KDL segments, one per link.
       KDL::Tree tree{};
       if (!kdl_parser::treeFromString(description.data, tree)) {
           RCLCPP_ERROR(get_logger(), "cannot parse the robot_description");
           return;
       }
       // The chain of segments from base_link to laser.
       KDL::Chain chain{};
       if (!tree.getChain("base_link", "laser", chain)) {
           RCLCPP_ERROR(get_logger(), "no chain from base_link to laser");
           return;
       }

- Lines 28 to 33: the URDF text becomes a tree, one segment per link.
- Lines 34 to 39: the chain of segments from ``base_link`` to ``laser``.

Step 2: The Chain Becomes a Frame
"""""""""""""""""""""""""""""""""

.. code-block:: cpp
   :caption: src/kdl_point_node.cpp, lines 40 to 50
   :linenos:
   :lineno-start: 40

       // The solver wants one angle per joint. Every joint on this chain
       // is fixed, so none has an angle: the log line below shows 0
       // joints. KDL::JntArray starts with all angles at zero anyway.
       const KDL::JntArray joints{chain.getNrOfJoints()};
       KDL::ChainFkSolverPos_recursive solver{chain};
       KDL::Frame base_t_laser{};
       if (solver.JntToCart(joints, base_t_laser) < 0) {
           RCLCPP_ERROR(get_logger(), "forward kinematics failed");
           return;
       }
       base_t_laser_ = base_t_laser;

- Lines 40 to 43: one angle per joint. This chain has none.
- Lines 44 to 49: forward kinematics gives the frame of ``laser`` in ``base_link``.
- Line 50: the frame is kept for every scan, because the URDF does not change.

Step 3: Two Frames Move the Point
"""""""""""""""""""""""""""""""""

The odometry pose becomes a frame, then two products move the point:

.. code-block:: cpp
   :caption: src/kdl_point_node.cpp, lines 68 to 73
   :linenos:
   :lineno-start: 68

       // The pose of base_link in odom: a rotation and a position.
       odom_t_base_ = KDL::Frame{
           KDL::Rotation::Quaternion(pose.orientation.x, pose.orientation.y,
                                     pose.orientation.z,
                                     pose.orientation.w),
           KDL::Vector{pose.position.x, pose.position.y, pose.position.z}};

.. code-block:: cpp
   :caption: src/kdl_point_node.cpp, lines 100 to 105
   :linenos:
   :lineno-start: 100

       // The point in the lidar's frame.
       const KDL::Vector in_laser{nearest_m * std::cos(angle_rad),
                                  nearest_m * std::sin(angle_rad), 0.0};
       // Frame * Frame chains two moves, Frame * Vector moves a point.
       const KDL::Frame odom_t_laser{*odom_t_base_ * *base_t_laser_};
       const KDL::Vector in_odom{odom_t_laser * in_laser};

- Lines 100 to 102: the point in ``laser``.
- Lines 103 and 104: frame times frame gives ``laser`` in ``odom``.
- Line 105: frame times vector gives the point in ``odom``.

Step 4: The New Dependencies
""""""""""""""""""""""""""""

Two message packages and KDL, in both files:

.. code-block:: xml
   :caption: package.xml, lines 19 to 22
   :linenos:
   :lineno-start: 19

     <depend>nav_msgs</depend>
     <depend>std_msgs</depend>
     <depend>kdl_parser</depend>
     <depend>orocos_kdl_vendor</depend>

.. code-block:: cmake
   :caption: CMakeLists.txt, lines 35 to 40
   :linenos:
   :lineno-start: 35

   find_package(nav_msgs REQUIRED) # the message type Odometry
   find_package(std_msgs REQUIRED) # the message type String (the URDF)
   # kdl_parser: turns the URDF text into a KDL tree of the robot
   find_package(kdl_parser REQUIRED)
   # orocos_kdl: KDL's frames, chains and forward kinematics
   find_package(orocos_kdl REQUIRED)

Step 5: The Same Wall, Two Ways
"""""""""""""""""""""""""""""""

Both nodes run with the robot at its start. The KDL node first prints the frame it read from the URDF:

.. code-block:: text

   base_link to laser: joints 0, position (0.020, 0.000, 0.131), yaw 3.142 rad (180.000 deg)
   nearest point: laser (-0.05, -1.91), odom (0.08, 1.91)
   nearest point: laser (0.03, -1.91), odom (-0.01, 1.91)

- ``tf2_echo base_link laser`` gives the same frame: (0.020, 0, 0.131), turned 180°.
- ``nearest_point_node`` prints the wall at about 1.91 m along :math:`y` in ``odom`` too. Each line is a different scan: :math:`x` moves with the lidar's noise.

KDL Frames or a tf2 Listener
""""""""""""""""""""""""""""

Both multiply the same transforms. They differ in where the transforms come from and which time they use:

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * -
     - tf2 listener
     - KDL frames
   * - **Transforms**
     - From ``/tf`` and ``/tf_static``, kept in a buffer.
     - From messages the node reads (a URDF, an odometry pose) or numbers it knows.
   * - **Time**
     - The scan's stamp: the robot's pose when the scan was taken.
     - The latest odometry message, whatever its time.
   * - **Which frames**
     - Any two frames of the tree, by name.
     - The frames the node builds.

- If the odometry pose were 50 ms old while the robot turns at 0.5 rad/s, it would be 0.025 rad off. At 1.9 m, the point moves about 0.05 m (0.025 × 1.9).
- In the simulation, the lidar's noise moved the point about 0.1 m, so a run could not show that error.

When a Lookup Fails
^^^^^^^^^^^^^^^^^^^

A frame can be missing, a tree can be in two pieces, or a time can be out of the buffer. tf2 throws an exception for each.

Three Exceptions, Three Causes
""""""""""""""""""""""""""""""

All of them are a ``tf2::TransformException``, so one ``catch`` gets them all.

``LookupException``
   A frame does not exist.

   .. code-block:: text

      "dok" passed to lookupTransform argument
      source_frame does not exist.

   The name is misspelled, or its broadcaster is not running. Check the spelling, then the node.

``ConnectivityException``
   Both frames exist, in two trees.

   .. code-block:: text

      Could not find a connection between 'odom'
      and 'lost' because they are not part of the
      same tree.Tf has two or more unconnected
      trees.

   Both frames are known, but no chain of parents joins them. One transform is missing.

``ExtrapolationException``
   The time is outside the buffer.

   .. code-block:: text

      Lookup would require extrapolation into the
      future.  Requested time 168.840000 but the
      latest data is at time 168.800000, when
      looking up transform from frame [base_link]
      to frame [odom]

   You asked for a time the buffer does not hold. Wait for it, or ask for the latest.

Waiting for a Late Transform
""""""""""""""""""""""""""""

The pose arrives 20 times a second. A question for "right now" is a little too early:

.. list-table::
   :header-rows: 1
   :widths: 42 58

   * - Asked at 168.84 s
     - What tf2 says
   * - now, no wait
     - extrapolation into the future: the latest data is at 168.80 s
   * - now, wait at most 0.2 s
     - OK: the pose at 168.84 s
   * - the latest (time zero)
     - OK: the newest transform it has

- Give the lookup a timeout: the last argument of ``lookupTransform`` and of ``transform``. The call waits inside the callback, at most that long.
- The next scan waits too, so keep the timeout short. When it runs out, tf2 throws, and our node drops the point: the run printed "point dropped" for a few scans, and went on.

Debugging Frames
----------------

The last section caught failed lookups in code. This section shows three tools that display the tree that is really running. Then it looks at broken trees, and at how each one shows.

Three Tools
^^^^^^^^^^^

``view_frames`` draws the tree, ``tf2_echo`` prints one transform, and RViz shows the frames in 3D.

Draw the Running Tree with view_frames
""""""""""""""""""""""""""""""""""""""

It listens for 5 s, then writes a PDF of the tree in the current folder.

.. code-block:: bash

   ros2 run tf2_tools view_frames

With the simulation and our four nodes, the PDF has 27 arrows. A static transform reports a rate of 10000 and a buffer of 0 s: it has no history. Four of the arrows, as ``view_frames`` measured them:

.. list-table::
   :header-rows: 1
   :widths: 34 22 22 22

   * - Arrow
     - Average rate
     - Buffer length
     - Kind
   * - ``odom`` to ``base_link``
     - 20.2
     - 3.90 s
     - dynamic
   * - ``odom`` to ``dock``
     - 10000
     - 0 s
     - static
   * - ``base_link`` to ``pan_link``
     - 20.2
     - 4.75 s
     - dynamic
   * - ``rplidar_link`` to ``laser``
     - 10000
     - 0 s
     - static

In the interactive slides, you click an arrow of this list to see its numbers.

See the Frames in 3D with RViz
""""""""""""""""""""""""""""""

RViz on the running simulation, with our four nodes. Three captures show it.

.. figure:: /_static/images/l13/rviz_all_frames.png
   :width: 60%
   :alt: An RViz view of the ROSbot's model on a dark gray background. The axes and white names of all its frames are drawn on top of one another near the robot, and many names overlap and cannot be read. Thin yellow lines join the frames to their parents.

   The whole robot: every frame at once.

.. figure:: /_static/images/l13/rviz_five_frames.png
   :width: 100%
   :alt: An RViz view of a dark gray floor grid. Five frames are drawn with colored axes and white names: odom at the left, dock at the right, and the robot's base_link, laser and pan_link close together near the middle. Yellow lines join odom to the robot and odom to dock. Red dots, the lidar's returns, form long lines that run along the hall's walls.

   Only five frames: ``odom``, ``base_link``, ``laser``, ``pan_link`` and ``dock``.

.. figure:: /_static/images/l13/rviz_fixed_map.png
   :width: 40%
   :alt: RViz's Displays panel. Under Global Options, the Fixed Frame reads map. Global Status shows a red error mark, and RobotModel is in red. Grid, TF and LaserScan are listed with check marks. The TF display has options Show Names, Show Axes and Show Arrows ticked.

   A fixed frame that does not exist: ``map``. The status turns red.

#. **The whole robot.** Every frame, 28 of them: the names cover each other. Untick some in the TF display.
#. **Only five frames.** ``odom``, ``base_link``, ``laser``, ``pan_link`` and ``dock``. The red dots are the lidar's returns, placed by tf2. They line up with the walls of the patrol world.
#. **A fixed frame that does not exist.** The status turns red. Nothing publishes ``map``, so RViz cannot place anything. Set the fixed frame to ``odom``.

Broken Trees
^^^^^^^^^^^^

Five mistakes, each one made on purpose in the simulation. The message is often far from the cause, so learn how each one looks.

Five Mistakes and Their Symptoms
""""""""""""""""""""""""""""""""

#. **A misspelled name.**

   .. code-block:: text

      "dok" passed to lookupTransform argument
      source_frame does not exist.

   A name in the code or in the command is wrong. Compare it with the names in ``view_frames``.

#. **A missing link.**

   .. code-block:: text

      Could not find a connection between
      'base_link' and 'dock' because they are not
      part of the same tree.Tf has two or more
      unconnected trees.

   One transform of the path is missing. Find the frame with no arrow to it, and start the node that sends it.

#. **One node on another clock.**

   .. code-block:: text

      Lookup would require extrapolation into the
      past.  Requested time 125.048000 but the
      earliest data is at time 1795584125.858243

   Two clocks: one node lacks ``use_sim_time``. The frame in the message is the node to fix.

#. **A broadcaster that stopped.**

   .. code-block:: text

      At time 231.852000000
      - Translation: [1.680, 0.000, 0.250]
      At time 231.852000000
      (the same time, over and over)

   No error at all: ``tf2_echo`` repeats the last transform. Look at the time, and restart the broadcaster.

#. **The wrong frame in a header.**

   .. code-block:: text

      nearest point in odom: (1.86, -1.90)
      (the wall is at y = 1.95)

   No error either: the frame exists. Check the result against something you know, such as the wall's place.

Two Parents for One Frame
"""""""""""""""""""""""""

Run one more broadcaster that gives ``base_link`` a second parent, ``map``. The last sender wins:

.. code-block:: bash

   ros2 run tf2_ros static_transform_publisher \
     --x 5 --frame-id map \
     --child-frame-id base_link
   ros2 run tf2_ros tf2_echo map base_link

.. code-block:: text

   At time 0.0
   - Translation: [5.000, 0.000, 0.000]
   Failure at 1795584260.107
   Exception thrown:Could not find a
   connection between 'map' and 'base_link'

- The last sender decides the parent. The new broadcaster sends once, and the listener answers once: 5 m.
- Then ``ekf`` sends again, 20 times a second: ``base_link`` is under ``odom``, and ``map`` is cut off.
- tf2 prints the list of frames and their parents: ``Frame base_link exists with parent odom.``
- So give a new frame its own name, under an existing one, as our ``dock`` and ``pan_link``.

When a Lookup Fails
"""""""""""""""""""

Check four questions in this order, from the cheapest to the slowest:

.. list-table::
   :header-rows: 1
   :widths: 8 42 50

   * -
     - Question
     - Tool
   * - 1
     - Is each name spelled right, and is it in the tree?
     - ``view_frames``
   * - 2
     - Is there a path between the two frames?
     - ``tf2_echo target source``
   * - 3
     - Are the times on one clock, and recent?
     - the times in ``tf2_echo``; ``use_sim_time``
   * - 4
     - Does each frame have one parent?
     - ``view_frames``, twice: the parent must not change

Next Class
----------

The next lecture is **Robot Autonomy Architecture**, on Tuesday, December 8, 2026: Sense-Plan-Act, and where AI and machine learning fit.

Before then:

- Complete the L13 :doc:`exercises <l13_exercises>` and :doc:`quiz <l13_quiz>` on ReadTheDocs.
- Read `REP 105 <https://www.ros.org/reps/rep-0105.html>`_ [1]_ and `ROS 2 Jazzy: tf2 <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html>`_ [2]_.

Also: :doc:`GP2 </assignments/gp2>`, due December 11, uses this lecture in Week 2: the checkpoint frames (R7) and the camera-to-``odom`` transform (R10).

.. [1] Wim Meeussen. REP 105: Coordinate Frames for Mobile Platforms. https://www.ros.org/reps/rep-0105.html.
.. [2] Open Robotics. tf2. https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html. ROS 2 Documentation: Jazzy.
.. [3] Open Robotics. Concepts: Tf2. https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Tf2.html. ROS 2 Documentation: Jazzy.
