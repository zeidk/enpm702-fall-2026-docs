====================================================
Lecture
====================================================

Before Class
------------

Two steps to do before class. Each has its commands.

#. Update your copy of the course repository, from ``~/ros2_ws/src/enpm702-fall-2026-ros`` (assuming you have already followed the `instructions <../../setup/ros_setup.html#ros-2-workspace>`__):

   .. code-block:: bash

      git fetch upstream
      git merge --no-edit upstream/main
      git push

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

.. admonition:: Coordinate frame
   :class: tip

   A coordinate frame :math:`\{A\}` is an origin :math:`O_A` and three mutually perpendicular unit vectors :math:`\hat{x}_A, \hat{y}_A, \hat{z}_A`. It is rigidly attached to one object, such as the floor, the robot or a sensor, and moves with it.

   - **Point coordinates.** A point :math:`P` has coordinates :math:`{}^{A}p = (x, y, z)` in :math:`\{A\}`: from :math:`O_A`, you reach :math:`P` by moving :math:`x` along :math:`\hat{x}_A`, :math:`y` along :math:`\hat{y}_A` and :math:`z` along :math:`\hat{z}_A`.

     .. math::

        P = O_A + x\,\hat{x}_A + y\,\hat{y}_A + z\,\hat{z}_A

   - **ROS convention** (REP 103 [1]_). Frames are right-handed (:math:`\hat{x}_A \times \hat{y}_A = \hat{z}_A`), with distances in meters. A body frame has :math:`x` forward, :math:`y` left and :math:`z` up.

.. grid:: 2
   :gutter: 3

   .. grid-item::

      .. figure:: /_static/images/l13/hand_axes.png
         :width: 75%
         :alt: Line drawing of a right hand, palm toward the viewer: the thumb points up, the index finger points to the upper left, and the middle finger points down to the left, toward the viewer, while the ring and little fingers are curled. Three arrows start where the index finger meets the thumb: a red arrow x along the index finger, a green arrow y along the middle finger, and a blue arrow z along the thumb.

         The axes of a right-handed frame: :math:`x` along the index finger, :math:`y` along the middle finger, :math:`z` along the thumb.

   .. grid-item::

      .. figure:: /_static/images/l13/hand_rotation.png
         :width: 50%
         :alt: Line drawing of a right hand in a thumbs-up fist, its palm toward the viewer. The hand grips a blue vertical arrow, z: it passes through the fist, hidden by the curled fingers except in the curl of the index finger and in the gap under the little finger, and shows below the fist and above it, between the index finger and the thumb, which points along it. Below the fist, an orange ring arrow circles the axis, its arrowhead in front, turning counterclockwise when seen from above: the way the fingers curl.

         A positive rotation: the thumb along the axis, here :math:`z`, and the curled fingers show the turn, counterclockwise seen from above.

.. figure:: /_static/images/l13/frame_notation_3d.png
   :width: 60%
   :alt: A 3D view on a grid of one-meter squares. Frame A has its origin O_A on the floor, with a red arrow x-hat A, a green arrow y-hat A and a blue arrow z-hat A, each one meter long. An orange point P floats above the floor. Dashed lines lead from O_A to P: 3 x-hat A along the red axis, then 2 y-hat A, then 2 z-hat A up, each labeled.

   Frame :math:`\{A\}` and a point :math:`P` at :math:`{}^{A}p = (3, 2, 2)` m, chosen for this example: :math:`P = O_A + 3\,\hat{x}_A + 2\,\hat{y}_A + 2\,\hat{z}_A`. One grid square is 1 m.

The Frame Names of REP 105
^^^^^^^^^^^^^^^^^^^^^^^^^^

REP 105 [2]_ names four frames and joins them in one chain, so any node can use any robot. Simulators and fixed arms add a fifth, ``world``, which is not included in REP 105.

.. list-table::
   :header-rows: 1
   :widths: 22 33 45

   * - Frame
     - Fixed to
     - Over time
   * - ``earth``
     - Earth's center
     - Joins robots' maps
   * - ``map``
     - The world
     - No drift; may jump
   * - ``odom``
     - The world
     - Drifts; never jumps
   * - ``base_link``
     - The robot
     - Moves with it
   * - ``world`` (not in REP 105)
     - The room
     - Never moves

.. figure:: /_static/images/l13/rep105_chain.png
   :width: 45%
   :alt: Four rounded boxes from top to bottom, earth, map, odom and base_link, joined by vertical lines. The boxes for earth and map have dashed edges. The links are labeled static, localization and odometry (ekf). The two links from map down to base_link are drawn in green, and the map and base_link boxes are filled in light blue.

   The REP 105 chain, each link labeled with who broadcasts it. Here ``map`` and ``base_link`` are picked: the two links between them are lit.

- Each line goes from a parent to its child: "The ``map`` frame is the parent of ``odom``, and ``odom`` is the parent of ``base_link``".
- Both ``map`` and ``odom`` locate the robot, but only ``odom`` is attached to ``base_link``: "each frame can only have one parent".
- A dashed box means that nothing publishes that frame in the course simulation.

Who broadcasts each link (REP 105, "Frame Authorities"):

- ``odom`` to ``base_link``: "computed and broadcast by one of the odometry sources". In the course simulation, the ``ekf``.
- ``map`` to ``odom``: "The transform from ``map`` to ``base_link`` is computed by a localization component. However, the localization component does not broadcast the transform from ``map`` to ``base_link``. Instead, it first receives the transform from ``odom`` to ``base_link``, and uses this information to broadcast the transform from ``map`` to ``odom``".
- ``earth`` to ``map``: "statically published and configured by the choice of map frame".

``world`` is the fixed frame of a Gazebo world and of a fixed robot arm. It is not on REP 105's chain, so the slide's table sets it apart below a dashed line.

.. dropdown:: The ``world`` frame

   **What it is.** The frame of the room, or of a simulated world. It never moves.

   **Where it comes from.** Gazebo's URDF tutorial (`Using a URDF in Gazebo <https://classic.gazebosim.org/tutorials?tut=ros_urdf>`_, section "Rigidly Fixing A Model to the World"):

      "If you would like your URDF model to be permanently attached to the world frame (the ground plane), you must create a "world" link and a joint that fixes it to the base of your model."

   The tutorial's URDF lines:

   .. code-block:: xml

      <link name="world"/>
      <joint name="fixed" type="fixed">
        <parent link="world"/>
        <child link="link1"/>
      </joint>

   **Who uses it.**

   - A fixed arm: its root is ``world``, as in the gripper example below.
   - A mobile robot: "you do not need this link or joint". Its root is ``odom`` or ``map``.

A robot keeps only the frames it needs. With one map, it has no ``earth``: "If the application only needs one map the ``earth`` coordinate frame is not expected to be present". With no localization, it has no ``map``. The course simulation has neither, so its root is ``odom``.

.. dropdown:: When a robot needs ``earth``

   **Why it exists.** REP 105 adds ``earth`` "to allow the interaction of multiple robots in different map frames".

   **An example, chosen for these notes.** Two delivery robots work in two buildings. Each building has its own map.

   - Each robot knows its pose in its own map.
   - The two maps have different origins.
   - To say where robot 2 is as seen from robot 1, both maps need a common parent: ``earth``.

   REP 105's tree for two robots:

   .. code-block:: text

      earth
      ├── map_1 → odom_1 → base_link1
      └── map_2 → odom_2 → base_link2

   **With one map**, every pose is already in that map, so no frame above it is needed.

.. dropdown:: When a robot needs ``map``

   **Who publishes it.** A localization node publishes ``map`` to ``odom``. REP 105: "a localization component constantly re-computes the robot pose in the ``map`` frame based on sensor observations".

   **Without localization**, nothing publishes ``map``, so the tree starts at ``odom``. That works for short trips, but in ``odom`` the pose "can drift over time, without any bounds" (REP 105).

   **An example, chosen for these notes.** After an hour of work, a robot drives back to its charging dock.

   - In ``odom``: the wheels slip, so the pose is off by the drift. Driving to the dock's ``odom`` coordinates misses the dock.
   - In ``map``: localization corrects the pose each time the robot sees the walls, so the dock stays where the map puts it.

In the interactive slides, hovering over ``world`` or over either sentence about ``earth`` and ``map`` opens the cards above. You click two frames in the table and the chain between them lights up. The slide says how many links it has and whether the course simulation publishes them: it has no ``map`` and no ``earth``, so a lookup through them fails there.

In the interactive slides, a card opens when you hover over a frame of the chain. The cards quote REP 105's source (``rep-0105.rst``, status Active, created 27 October 2010). Here is what each says:

- ``earth``: "The coordinate frame called ``earth`` is the origin of ECEF". ECEF means Earth-Centered, Earth-Fixed: a frame at the center of the Earth that turns with it. It is "designed to allow the interaction of multiple robots in different map frames". "If the application only needs one map the ``earth`` coordinate frame is not expected to be present". Here: not in the course simulation.
- ``map``: "a world fixed frame, with its Z-axis pointing upwards". The robot's pose in it "should not significantly drift over time", but it "can change in discrete jumps at any time": a localization node corrects the pose when new sensor data arrives. Here: not used. Nothing publishes it in the course simulation.
- ``odom``: "a world-fixed frame". The robot's pose in it "can drift over time, without any bounds", but it is "guaranteed to be continuous": it changes "without discrete jumps". It is "computed based on an odometry source, such as wheel odometry, visual odometry or an inertial measurement unit". Here: the ROSbot starts at its origin, and the ``ekf`` publishes ``odom`` to ``base_link``.
- ``base_link``: "rigidly attached to the mobile robot base". It "can be attached to the base in any arbitrary position or orientation": each robot picks a point. Here: on the floor under the ROSbot's center, :math:`x` forward, :math:`y` left.

Why Frames
^^^^^^^^^^

A mobile robot, an arm and a car each see objects with sensors and must act on them. Each needs to know where the objects are in another frame. The three examples below use the same idea. The object stands still, and its numbers change with the frame you measure them in.

In all three tables, the positions are chosen for the example. The ROSbot's camera mount is the simulation's.

A Robot Drives to What It Sees
""""""""""""""""""""""""""""""

The camera sees a ball. This robot has no map, so it needs the ball in ``odom`` to drive to it.

.. figure:: /_static/images/l13/story_rosbot.png
   :width: 100%
   :alt: A 3D view of the ROSbot on a grid. A green see-through pyramid, the camera's field of view, opens ahead of the robot and holds an orange ball. Three frames are drawn and named: camera, base_link and odom. Violet dashed arrows, tagged 1, 2 and 3, join odom to base_link (3), base_link to the camera (2) and the camera to the ball (1). A green dashed arrow tagged with a question mark joins odom to the ball. On the right, a table gives the ball's x, y and z in meters: camera 1.32, 0.55, -0.13; base_link 1.30, 0.55, 0.06; odom 0.80, 0.15, 0.06, the odom row picked. A box under it says: odometry says where the robot is in odom; from where the robot is (3), where the camera is on it (2) and where the ball is in the camera (1), the robot computes (?), where the ball is in odom.

   The ball in three frames, with the ``odom`` row picked. Tag 1 is the camera, 2 is ``base_link`` and 3 is ``odom``. The violet arrows are the transforms the robot knows, and the green arrow with a question mark is the one it computes from them.

Each row of the table says where its numbers come from:

#. The camera sees the ball and measures where it is: :math:`x` straight ahead and :math:`y` to its left. It sees 60° across and 36° up and down.
#. The camera is bolted to the robot. From where the camera is on the robot (2) and where the ball is in the camera (1), the robot computes where the ball is in ``base_link`` (?).
#. Odometry says where the robot is in ``odom``. From where the robot is (3), where the camera is on it (2) and where the ball is in the camera (1), the robot computes where the ball is in ``odom`` (?). The ball does not move, so its ``odom`` numbers never change.

In the interactive slides, Play turns the robot on the spot toward the ball, then drives it straight until the ball is 0.30 m ahead of ``base_link``. At the end, the ball is at (0.32, 0.00, -0.13) m in the camera frame and at (0.30, 0.00, 0.06) m in ``base_link``. In ``odom`` it is still at (0.80, 0.15, 0.06) m.

A Gripper Grasps What Its Camera Sees
"""""""""""""""""""""""""""""""""""""

A camera on the gripper sees a cube. The arm moves from its base, so it needs the cube in ``base_link``. A fixed arm has no ``odom`` or ``map``: its root is the room's frame, ``world``.

.. figure:: /_static/images/l13/story_arm.png
   :width: 100%
   :alt: A 3D view of a robotic arm drawn as a see-through model, bent over a gray stand that holds an orange cube. A red box, the camera, sits at the gripper, with a green see-through pyramid pointing at the cube. Four frames are drawn and named: camera and end_effector_link at the gripper, base_link at the foot of the arm, and world on the floor to the right. Violet dashed arrows, tagged 1 to 4, join world to base_link (4), base_link to end_effector_link (3), end_effector_link to the camera (2) and the camera to the cube (1). A green dashed arrow tagged with a question mark joins world to the cube. On the right, a table gives the cube's x, y and z in meters: camera 0.45, 0.00, 0.00; end_effector_link -0.41, 0.05, 0.41; base_link 0.47, -0.88, 1.20; world -1.13, 0.02, 1.20, the world row picked. A box under it says: the base is bolted at a known place in the room; from that (4) and the chain 3, 2, 1, the arm computes (?), where the cube is in world.

   The cube in four frames, with the ``world`` row picked. Tag 1 is the camera, 2 is ``end_effector_link``, 3 is ``base_link`` and 4 is ``world``. The violet arrows are known, and the green arrow is computed from them.

Each row of the table says where its numbers come from:

#. The camera is mounted on the gripper and measures the cube from there, so its numbers change at every step of the motion.
#. From where the camera is fixed on the gripper (2) and where the cube is in the camera (1), the arm computes where the cube is from ``end_effector_link`` (?). ``end_effector_link`` is the point between the fingers, with no part of its own.
#. The joint angles say where the gripper is in ``base_link``. With that, where the camera is on it (2) and where the cube is in the camera (1), the arm computes where the cube is in ``base_link`` (?).
#. The base is bolted at a known place in the room. From that (4) and the chain 3, 2, 1, the arm computes where the cube is in ``world`` (?).

The Play motion is the last second of the arm's own recorded motion, before the gripper ends level with its fingers vertical. At the end, the cube is at (-0.09, -0.06, -0.20) m in the camera frame. The cube stands where the fingertips end. The ``world`` frame sits at (1.6, -0.9, 0) m in ``base_link``, chosen for this example. The camera's field of view, 60° by 36°, is the one of the ROSbot's camera, chosen for this example.

A Car Places a Pedestrian on the Road
"""""""""""""""""""""""""""""""""""""

The car's camera sees a pedestrian ahead. To plan its stop, the car needs the pedestrian on the ``map``, through REP 105's chain: ``map``, ``odom``, ``base_link``.

.. figure:: /_static/images/l13/story_car.png
   :width: 100%
   :alt: A 3D view of a white see-through Tesla Model 3 on a gray two-lane road, with a crosswalk far ahead and a small orange pedestrian on it. A green see-through pyramid, the camera's field of view, opens ahead of the car. Four frames are drawn and named: camera, behind the windshield; base_link, on the road under the rear axle; odom, on the road behind the car; and map, on the center line beside odom. Violet dashed arrows, tagged 1 to 4, join map to odom (4), odom to base_link (3), base_link to the camera (2) and the camera to the pedestrian (1). A green dashed arrow tagged with a question mark joins map to the pedestrian. On the right, a table gives the pedestrian's x, y and z in meters: camera 24.93, 1.15, -1.32; base_link 26.50, 1.15, 0.00; odom 28.50, 1.15, 0.00; map 26.50, -0.60, 0.00, the map row picked. A box under it says: localization says where odom is on the map; from that (4) and the chain 3, 2, 1, the car computes (?), where the pedestrian is on the map.

   The pedestrian in four frames, with the ``map`` row picked. Tag 1 is the camera, 2 is ``base_link``, 3 is ``odom`` and 4 is ``map``. The violet arrows are known, and the green arrow is computed from them.

Each row of the table says where its numbers come from:

#. The camera behind the windshield, 1.32 m above the road, measures the pedestrian. In the interactive slides, Play drives the car up to the crosswalk, and these numbers shrink.
#. The camera is mounted at a known place on the car. From where the camera is on the car (2) and where the pedestrian is in the camera (1), the car computes where the pedestrian is in ``base_link`` (?), to plan its stop.
#. Odometry says where the car is in ``odom``, the frame where it started counting. From that (3) and the chain 2, 1, the car computes where the pedestrian is in ``odom`` (?).
#. Localization says where ``odom`` is on the map. From that (4) and the chain 3, 2, 1, the car computes where the pedestrian is on the map (?).

The car stops 3 m before the crosswalk. At the end of the motion, the pedestrian is at (6.57, 1.15, -1.32) m in the camera frame and at (8.14, 1.15, 0.00) m in ``base_link``. The ``odom`` frame sits at (-2, -1.75, 0) m in ``map``, in the car's lane 2 m behind its start, chosen for this example. The pedestrian does not move, so its ``odom`` and ``map`` numbers never change. The camera's field of view, 60° by 36°, is the one of the ROSbot's camera, chosen for this example.

Frames of a Robot
^^^^^^^^^^^^^^^^^

Every part of a robot has its own frame. The world has one too.

One Point, Two Sets of Numbers
""""""""""""""""""""""""""""""

One point, read in two frames: ``odom``, fixed to the world, and ``base_link``, fixed to the robot.

.. figure:: /_static/images/l13/point_two_frames.png
   :width: 70%
   :alt: A 3D view of a large grid. The odom frame, with red, green and blue axes, is at the lower left. The ROSbot, very small, stands to the right with its base_link frame. An orange point floats above the floor, joined to the origin of each frame by a dashed line.

   The point at (3, 1, 0.5) m in ``odom``, with the robot at (2, -1, 0) m and turned 30°.

In the interactive slides, six sliders move the point in :math:`x`, :math:`y` and :math:`z` and the robot in :math:`x`, :math:`y` and yaw, and the page shows both sets of numbers. The figure shows the start values: the point at (3, 1, 0.5) m in ``odom``, and the robot at (2, -1, 0) m with a yaw of 30°. The point is at (1.87, 1.23, 0.50) m in ``base_link``.

A point that stands still keeps its ``odom`` numbers when the robot turns, and its ``base_link`` numbers change.

Stamped Messages Name Their Frame
"""""""""""""""""""""""""""""""""

A position is only useful if you know which frame it was measured from. Stamped messages carry a header, and its ``frame_id`` names that frame. A plain ``geometry_msgs/msg/Point`` or ``Pose`` has no header, so it cannot tell you.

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

   Where one frame, the child :math:`\{B\}`, is in another frame, the parent :math:`\{A\}`: a translation and a rotation, written together as :math:`{}^{A}T_B`. In ROS, every frame except the root of the tree is defined by its transform from its parent.

   - **Translation** :math:`{}^{A}t_B`: the position of :math:`O_B` in :math:`\{A\}`, in meters.
   - **Rotation** :math:`{}^{A}R_B`: a 3×3 matrix whose columns are :math:`\hat{x}_B, \hat{y}_B, \hat{z}_B` written in :math:`\{A\}`. ROS sends and stores it as a quaternion, four numbers (next section); ``tf2::Transform`` turns it back into this matrix. A turn by :math:`\theta` about :math:`z`:

     .. math::

        {}^{A}R_B = \begin{bmatrix}\cos\theta & -\sin\theta & 0\\ \sin\theta & \cos\theta & 0\\ 0 & 0 & 1\end{bmatrix}

   - **A point** known in :math:`\{B\}` is found in :math:`\{A\}` with

     .. math::

        {}^{A}p = {}^{A}R_B\,{}^{B}p + {}^{A}t_B

.. figure:: /_static/images/l13/transform_3d.png
   :width: 60%
   :alt: A 3D view on a grid of one-meter squares with two frames, each drawn as red, green and blue arrows one meter long. Frame A is at the left, at its origin O_A. Frame B, at its origin O_B, is two meters along x-hat A and one meter along y-hat A, turned 90 degrees: its red x-hat B points the way of the green y-hat A, and its green y-hat B points back the way of x-hat A, toward A. A violet dotted arrow labeled A t B goes from O_A to O_B. An orange point P floats above the floor, joined to O_B by dashed lines, along x-hat B and then up.

   Frame :math:`\{B\}` in frame :math:`\{A\}`, with a point :math:`P`. The violet arrow is the translation :math:`{}^{A}t_B`.

The numbers in the figure are chosen for this example: :math:`{}^{A}t_B = (2, 1, 0)` m, :math:`\theta = 90°` and :math:`{}^{B}p = (2, 0, 1)`. The place of :math:`P` in :math:`\{A\}` comes in two steps:

#. Turn :math:`{}^{B}p` by 90° about :math:`z`: :math:`{}^{A}R_B\,{}^{B}p = (0, 2, 1)`.
#. Add :math:`{}^{A}t_B`: :math:`{}^{A}p = (0, 2, 1) + (2, 1, 0) = (2, 3, 1)`.

A Transform in Numbers
""""""""""""""""""""""

Move and turn the child frame :math:`\{B\}`. The box gives its rotation three ways: the matrix of ``tf2::Transform``, a URDF's roll, pitch and yaw, and the quaternion :math:`(x, y, z, w)` of a ``/tf`` message.

.. figure:: /_static/images/l13/transform_numbers_3d.png
   :width: 100%
   :alt: Left, a 3D view on a grid with frame A at the origin and frame B two meters along x-hat A and one along y-hat A, turned 90 degrees, joined by a violet dotted arrow labeled A t B. Right, six sliders: x 2.0, y 1.0 and z 0.0 meters, roll 0, pitch 0 and yaw 90 degrees. Under them a box reads: translation A t B = (2.0, 1.0, 0.0) m; tf2::Transform A R B = the matrix with rows (0.00, -1.00, 0.00), (1.00, 0.00, 0.00), (0.00, 0.00, 1.00); URDF rpy = (0.000, 0.000, 1.571) rad; /tf quaternion (x, y, z, w): (0.000, 0.000, 0.707, 0.707).

   The child frame at the start values, the same pose as the example above.

The start values are the pose of the example above: :math:`{}^{A}t_B = (2, 1, 0)` m, turned 90° about :math:`z`. The same rotation, three ways:

- **The matrix**, as ``tf2::Transform`` holds it: its first column, :math:`(0, 1, 0)`, is :math:`\hat{x}_B` written in :math:`\{A\}`, so :math:`\hat{x}_B` points along :math:`\hat{y}_A`.
- **Roll, pitch and yaw**, as a URDF writes them: (0, 0, 1.571) rad, since 90° is 1.571 rad.
- **The quaternion** :math:`(x, y, z, w)`, as a ``/tf`` message carries it: (0, 0, 0.707, 0.707). For a turn by :math:`\theta` about :math:`z`, it is :math:`(0, 0, \sin(\theta/2), \cos(\theta/2))`.

A ``geometry_msgs/msg/Transform`` carries a ``Vector3`` translation and a ``Quaternion`` rotation, and tf2's buffer stores each transform the same way. ``tf2::Transform``, the class that moves a point, holds the rotation as a 3×3 matrix.

In the interactive slides, six sliders move :math:`\{B\}` along :math:`x` (-1 to 3 m), :math:`y` (-2 to 2 m) and :math:`z` (0 to 2 m) and turn it by roll (-180° to 180°), pitch (-90° to 90°) and yaw (-180° to 180°), and the box follows. The rotation is built as a URDF and tf2's ``setRPY`` read the three angles: roll about :math:`x`, then pitch about :math:`y`, then yaw about :math:`z`, all about the fixed axes of :math:`\{A\}`.

A Gimbal lock button sets the pitch to 90°. Then :math:`\hat{x}_B` points straight down, on the same vertical line as the yaw axis, and the view draws that line dashed through :math:`O_B`. Roll turns :math:`\{B\}` about :math:`\hat{x}_B` and yaw turns it about that line, so both turn it about one line: two different pairs of angles give the same frame. At pitch +90°, a roll of +30° gives the same frame as a yaw of -30°. At pitch -90°, it gives the same frame as a yaw of +30°. This is called gimbal lock.

.. admonition:: A frame and a transform
   :class: important

   - A **coordinate frame** is the origin and the three axes themselves.
   - A **transform** (or pose) is the position and orientation of one frame, measured in another.

tf2
"""

.. admonition:: tf2
   :class: tip

   The ROS 2 library that keeps track of many coordinate frames and how they change over time [3]_.

tf2 does three things:

- **Keeps a tree.** Each frame is joined to its parent by a transform: the frame's pose in that parent. The next part draws the ROSbot's tree.
- **Answers questions.** It answers questions such as "What is the current pose of the base frame in the map frame?" On the ROSbot: where is ``laser`` in ``odom`` now? Where was ``base_link`` 0.1 s ago?
- **Lives in each node.** It is a library, not a node. Your node uses it to read ``/tf`` and ``/tf_static``.

The tree follows two rules:

- **One parent.** The root, at the top of the tree, has none. No frame ever has two (see "Two Parents for One Frame" below).
- **One tree.** Every frame reaches the root through its parents. One that does not is in a second tree, and tf2 cannot connect two trees (see "Three Exceptions, Three Causes" below).

One Parent per Frame
""""""""""""""""""""

Each frame below the root has a pose in its parent. A blue frame never moves there, and an orange one does.

.. figure:: /_static/images/l13/frame_tree_all.png
   :width: 100%
   :alt: The frame tree of the course simulation drawn as rounded boxes joined by lines. odom is at the top. Under it is base_link, in orange, with logical_camera_link beside it, marked with an asterisk. A note at the lower left reads: * added by the launch file, not part of the URDF. Under base_link is body_link, with camera_mount_link beside it. Under body_link, in a column on the left, are the four wheel frames fl_wheel_link, fr_wheel_link, rl_wheel_link and rr_wheel_link, in orange, then cover_link, rplidar_link and laser. In a column in the middle are fl_range, fr_range, rl_range, rr_range and imu_link. Under camera_mount_link on the right is oak_link, with the OAK camera's frames under it, among them oak_rgb_camera_frame and oak_rgb_camera_optical_frame.

   The frame tree of the course simulation, with 26 frames. Orange frames move in their parent, and blue frames never do.

The tree has all 26 frames of the simulation. ``odom`` is at the top, and ``base_link`` is under it, then ``body_link`` and ``logical_camera_link``. ``body_link`` has eleven children: the four wheels, the four range sensors, ``imu_link``, ``cover_link`` and ``camera_mount_link``. The lidar frames sit under ``cover_link`` (``rplidar_link``, then ``laser``) and the camera frames under ``camera_mount_link`` (``oak_link`` and the frames under it). The orange frames are ``base_link`` and the four wheels. The others never move in their parent. ``logical_camera_link`` is not part of the robot's URDF: the course's launch file, ``gp2_sim.launch.py``, adds it with a ``static_transform_publisher``, 0.12 m ahead of and 0.20 m above ``base_link``. The asterisk on its box marks it.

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

In the interactive slides, you click a box to see its pose in its parent: the position (x, y, z) and the orientation (x, y, z, w). Each orange box carries a dot that slowly grows and shrinks, because its transform comes again and again on ``/tf``, standing still or not. Play drives the ROSbot 0.8 m and turns it 90° to the left, and the wheels turn; four Plays close a square. The pose of ``base_link`` and of the wheels updates as the robot moves. A second click on another box shows the second frame in the first, and the path between them is lit. With two boxes picked, a tag 1 or 2 on each box, and beside its name, shows which was picked first.

.. figure:: /_static/images/l13/frame_tree_two_picks.png
   :width: 100%
   :alt: The frame tree again, with a thick green path from laser up through rplidar_link, cover_link and body_link, and down to imu_link. Both laser and imu_link have a light blue fill. Beside the tree is a small 3D view of the ROSbot with the axes of laser and imu_link. Below it, a card says imu_link in laser, and a table gives the position x 0.017, y 0.050, z -0.045 meters and the orientation x 0.00, y 0.00, z -1.00, w 0.00. Under the tree, a bar says laser T imu_link: 4 transforms, one per lit edge, with a button that shows the result.

   Two frames picked: ``laser`` first, then ``imu_link``. The pose of ``imu_link`` in ``laser`` is the product of the 4 transforms along the lit path.

Exactly one path joins any two frames: tf2 multiplies the transforms along it. For ``laser`` and ``imu_link``, the path has 4 edges, and the pose of ``imu_link`` in ``laser`` is (0.017, 0.050, -0.045) m, with the orientation (0, 0, -1, 0). In the interactive slides, a button shows the whole product, with one factor per lit edge. A step down the tree is the transform as stored, and a step up is its inverse.

The Frames Between the Camera and ``base_link``
"""""""""""""""""""""""""""""""""""""""""""""""

The camera's image frame sits four transforms below ``base_link``. Each one is a measurement by the maker of that part.

.. figure:: /_static/images/l13/camera_chain.png
   :width: 60%
   :alt: Five rounded boxes from top to bottom, joined by a vertical line: base_link, body_link, camera_mount_link, oak_link and oak_rgb_camera_frame. The links are labeled 0.0425 m up, 0.0141 m back and 0.125 m up, 0.01 m back and 0.02 m up, and no offset. A bracket on the right marks the first three boxes as the ROSbot description (Husarion) and the last two as the camera description (Luxonis).

   The camera's chain in the simulation, with the offset of each frame in its parent.

- ``base_link``: the REP 105 frame, on the floor under the robot's center. Navigation and every other node use it, so it stays the root of the robot.
- ``body_link``: the body, 0.0425 m up from ``base_link``: the wheel radius, at the axles. The body's 3D model and the parts on it (IMU, range sensors, cover, wheels) are measured from here.
- ``camera_mount_link``: a mounting point on the body, 0.0141 m back and 0.125 m up from ``body_link``. It has no shape. Husarion defines it so that any camera can be attached at a known place.
- ``oak_link``: the center of the OAK-D Pro camera, 0.01 m back and 0.02 m up from the mount. Luxonis, the camera's maker, places the camera's own sensors from this frame.
- ``oak_rgb_camera_frame``: the color sensor, at ``oak_link`` (no offset). The image carries this frame. The left and right sensors sit 0.0375 m to each side of it.

Each maker describes only its own part, so moving the mount or swapping the camera changes one transform. tf2 multiplies the four, so a node gets the camera in ``base_link`` with one lookup.

Print One Transform with tf2_echo
"""""""""""""""""""""""""""""""""

Start the simulation. In a second terminal, ask tf2 for the transform of ``laser`` in ``base_link``:

.. code-block:: bash

   ros2 launch gp2_bringup gp2_sim.launch.py

.. code-block:: bash

   ros2 run tf2_ros tf2_echo base_link laser

.. code-block:: text

   At time 0.0
   - Translation: [0.020, 0.000, 0.131]
   - Rotation: in Quaternion (xyzw) [0.000, 0.000, 1.000, 0.000]
   - Rotation: in RPY (radian) [0.000, -0.000, 3.142]
   - Rotation: in RPY (degree) [0.000, -0.000, 180.000]

- **Target, then source.** The first name is the target frame, the second the source. tf2 prints where ``laser`` is in ``base_link``.
- **Translation.** The lidar is 0.020 m ahead of ``base_link`` and 0.131 m above it.
- **Rotation.** The lidar is turned by 180° about :math:`z`: its :math:`x` axis points backward. A point ahead of the robot has a negative :math:`x` in ``laser``.
- **At time 0.0.** This transform never changes, so it has no time of its own.

.. _l13-draw-tree:

Draw the Whole Tree
"""""""""""""""""""

``tf2_echo`` prints one transform. ``rqt_tf_tree`` draws the whole tree, here of the simulation alone, and ``view_frames`` writes it to a PDF. Start the simulation, then either tool in a second terminal:

.. code-block:: bash

   ros2 launch gp2_bringup gp2_sim.launch.py

.. code-block:: bash

   ros2 run rqt_tf_tree rqt_tf_tree

.. code-block:: bash

   ros2 run tf2_tools view_frames

``view_frames`` listens for 5 s, then writes a PDF of the tree in the current folder. The simulation alone has 25 arrows, one for each frame below ``odom``. Each arrow carries five lines: the broadcaster, the average rate, the buffer length, the most recent transform and the oldest transform. A static transform reports an average rate of 10000.0 and a buffer length of 0.0: it has no history. Four of the arrows, from one recording of the simulation:

.. list-table::
   :header-rows: 1
   :widths: 34 22 22 22

   * - Arrow
     - Average rate
     - Buffer length
     - Kind
   * - ``odom`` to ``base_link``
     - 20.36
     - 2.996
     - dynamic
   * - ``body_link`` to ``fl_wheel_link``
     - 17.667
     - 3.0
     - dynamic
   * - ``base_link`` to ``body_link``
     - 10000.0
     - 0.0
     - static
   * - ``rplidar_link`` to ``laser``
     - 10000.0
     - 0.0
     - static

In the interactive slides, the tree is drawn top to bottom, as ``rqt_tf_tree`` draws it. A click opens it over the whole window, where the mouse wheel zooms and a drag moves it, and a click on an arrow shows its five lines.

``rqt_tf_tree`` draws the live tree in a window. Its Refresh button, the second in the toolbar, draws the tree again whenever you like. ``view_frames`` cannot: it writes one PDF and stops. ``rqt_tf_tree`` writes no file.

.. figure:: /_static/images/l13/rqt_tf_tree_drawn.png
   :width: 100%
   :alt: The frame tree of the simulation, drawn left to right as ellipses joined by arrows. odom points to base_link, which has two children, logical_camera_link and body_link. body_link has eleven children: fl_range, fr_range, rl_range, rr_range, camera_mount_link, cover_link, imu_link and the four wheel links. camera_mount_link leads to oak_link, whose children are oak_imu_frame, oak_left_camera_frame, oak_model_origin, oak_rgb_camera_frame and oak_right_camera_frame; each of the three camera frames has an optical frame. cover_link leads to rplidar_link, then laser. In the lower left: Recorded at time: 1795584025.31282 s.

   The frame tree of the simulation alone, from the same run as the table, laid out as ``rqt_tf_tree`` lays it out. The table gives the five lines of four of its arrows.

.. _l13-see-rviz:

See the Frames in RViz
""""""""""""""""""""""

RViz draws the frames in 3D, on the running simulation. The launch argument ``rviz:=true`` starts RViz with the simulation (its default is ``false``):

.. code-block:: bash

   ros2 launch gp2_bringup gp2_sim.launch.py rviz:=true

Three captures show it.

.. figure:: /_static/images/l13/rviz_sim_all_crop.png
   :width: 70%
   :alt: An RViz view, from above and in front, of the ROSbot's semi-transparent 3D model on a dark gray background. The red, green and blue axes and the white names of all its frames are drawn on top of one another. Names such as body_link, base_link, cover_link, imu_link, the wheel links and the range sensors can be read, but near the top the camera frames' names pile up in an unreadable cluster. Thin yellow lines join the frames to their parents. logical_camera_link floats above the robot, with its own axes.

   The whole robot: every frame at once.

.. figure:: /_static/images/l13/rviz_sim_selected_crop.png
   :width: 100%
   :alt: An RViz view of a dark gray floor grid. At the far left, odom is a small set of red, green and blue axes. A long thin yellow line runs from it to the ROSbot at the right, about two thirds of a meter ahead, drawn as a semi-transparent model. On the robot, the names base_link, fl_wheel_link and laser are readable, and logical_camera_link floats above its front with its own axes. Thin yellow lines join each frame to its parent.

   Only five frames: ``odom``, ``base_link``, ``laser``, ``fl_wheel_link`` and ``logical_camera_link``.

.. figure:: /_static/images/l13/rviz_sim_fixed_map_crop.png
   :width: 40%
   :alt: RViz's Displays panel. Under Global Options, the Fixed Frame reads map. Global Status shows a red error mark, and RobotModel is in red. Grid, TF and LaserScan are listed with check marks. The TF display has the options Show Names, Show Axes and Show Arrows ticked, a Marker Scale of 0.25 and a Frame Timeout of 15.

   A fixed frame that does not exist: ``map``. The status turns red.

#. **The whole robot.** Every frame, 26 of them: the names cover each other. Untick some in the TF display.
#. **Only five frames.** Five frames ticked in the TF display. Each yellow line joins a frame to its parent.
#. **A fixed frame that does not exist.** The status turns red. Nothing publishes ``map``, so RViz cannot place anything. Set the fixed frame to ``odom``.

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

Check the Tree's Topics Yourself
""""""""""""""""""""""""""""""""

With the simulation running, these commands in a second terminal show the two topics that carry the tree.

Start the simulation:

.. code-block:: bash

   ros2 launch gp2_bringup gp2_sim.launch.py

Read the fixed frames. The command prints one message of fixed frames. They are sent once, and a late listener still gets them.

.. code-block:: bash

   ros2 topic echo --once /tf_static

Watch the moving frames: ``odom`` to ``base_link`` and the four wheels, again and again.

.. code-block:: bash

   ros2 topic echo /tf

Check the rate. ``/tf`` gets about 36 messages a second on the PC used for these notes, from ``ekf`` and ``robot_state_publisher``. Each is set to 20 messages a second of simulated time, and ``ros2 topic hz`` counts real time, so the number depends on how fast your PC runs the simulation. ``ros2 topic hz /tf_static`` prints nothing: no new message arrives.

.. code-block:: bash

   ros2 topic hz /tf
   ros2 topic hz /tf_static

Find the publishers. The output says "Publisher count: 3", then gives each publisher's node name: ``ekf``, ``robot_state_publisher`` and ``differential_drive_controller``.

.. code-block:: bash

   ros2 topic info /tf --verbose

The odom Frame and /odometry/filtered
"""""""""""""""""""""""""""""""""""""

``odom`` is a frame, and ``/odometry/filtered`` is a topic. One node, ``ekf``, gives both their meaning.

.. figure:: /_static/images/l13/ekf_odom.png
   :width: 100%
   :alt: A diagram, left to right. Two boxes on the left, odometry/wheels and imu/data, under the label topics in, each have an arrow to a box in the middle named ekf. An arrow goes from ekf to a box at the upper right named /tf, with the text odom to base_link. A second arrow goes from ekf to a large box at the lower right named /odometry/filtered, with the text header.frame_id odom, child_frame_id base_link, pose, twist and their covariances.

   The ``ekf`` node sends one estimate twice.

- **Who keeps odom.** ``ekf`` is the only node that sends the transform from ``odom`` to ``base_link``: its configuration (``config.yaml`` of ``rosbot_localization``) names ``odom`` as its ``world_frame`` and sets ``publish_tf`` to true. No node sends a pose for ``odom`` itself: it is the root of the tree. ``odom`` starts where the robot stood when ``ekf`` started, wherever the robot spawned. Right after the start (4.3 s), its message reads (0, 0).
- **One estimate.** ``ekf`` fuses the wheels' odometry and the IMU, 20 times a second, into one estimate: where ``base_link`` is in ``odom``.
- **Sent twice.** ``ekf`` sends that estimate twice: as a message on ``/odometry/filtered``, for nodes, with its velocity and uncertainty, and, because ``publish_tf`` is true, as the transform on ``/tf``, so tf2 can use it.

Static Broadcasters
-------------------

A **broadcaster** is an object from ``tf2_ros`` that your node holds. It publishes each ``TransformStamped`` you give it, so your node creates no publisher of its own.

A **static broadcaster** sends a frame that never moves in its parent once, on ``/tf_static``, and keeps it for listeners that start later. Use one for anything fixed: a sensor bolted to the robot, or a place in the room. Here, a charging dock.

The Message
^^^^^^^^^^^

Every transform, static or dynamic, is sent as the same message type, ``geometry_msgs/msg/TransformStamped``.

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
   :width: 80%
   :alt: A 3D view of a floor grid with two frames, each with a red x axis, a green y axis and a blue z axis. odom is at the left. dock is at the right, on a flat grey slab, with its red x axis pointing the way odom's green y axis points. A thin line goes from odom to dock.

   The example of this section: a dock, the child, placed in ``odom``, the parent.

The example is a dock 2 m ahead of ``odom``'s origin and 2 m to its right, turned 90° to the left.

#. ``header.stamp``: its time. It comes from the node's clock. tf2 ignores it for a static frame, and it matters for a frame that moves.
#. ``header.frame_id``: the **parent**. It is the frame the numbers are measured in. Here: ``odom``.
#. ``child_frame_id``: the **child**. It is the frame the message describes, placed in the parent. Here: ``dock``.
#. ``transform.translation``: where the child is. Here (2, -2, 0): from the parent's origin, 2 m along its :math:`x` and 2 m to its right.
#. ``transform.rotation``: how it is turned. Here (0, 0, 0.707, 0.707): the child's axes are turned by 90° to the left.

In the interactive slides, you click a field and the drawing marks it. A click on the parent or the child lights that frame and names it.

Write a Static Broadcaster
^^^^^^^^^^^^^^^^^^^^^^^^^^

- The node holds one object of type ``tf2_ros::StaticTransformBroadcaster``.
- It fills one ``TransformStamped`` for ``dock``, under ``odom``, and publishes it once with ``sendTransform``.
- The node keeps running, so the broadcaster can hand the frame to listeners that start later.

Coding the Dock Frame Together
""""""""""""""""""""""""""""""

Publish one frame, ``dock``, under ``odom``: a charging dock 2 m ahead of the robot's start and 2 m to its right, facing north.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - | ``dock_frame_node.hpp``
       | ``dock_frame_node.cpp``
       | ``dock_frame_main.cpp``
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
     - Why the dock node needs it
   * - ``rclcpp``
     - The ROS 2 C++ library. The dock node is an ``rclcpp::Node``.
   * - ``geometry_msgs``
     - Holds ``TransformStamped``, the message the dock node sends.
   * - ``sensor_msgs``
     - Holds ``LaserScan``. The dock node does not need it, so its line in ``CMakeLists.txt`` leaves it out.
   * - ``tf2``
     - Frame math, with no ROS in it. The dock node builds its rotation as a ``tf2::Quaternion``.
   * - ``tf2_ros``
     - Sends and receives transforms. The dock node uses ``tf2_ros::StaticTransformBroadcaster``.
   * - ``tf2_geometry_msgs``
     - Converts tf2 types to messages. ``tf2::toMsg`` turns the quaternion into the message's rotation.

The Broadcaster Is a Member
"""""""""""""""""""""""""""

The node owns a ``tf2_ros::StaticTransformBroadcaster``, which publishes on ``/tf_static``:

.. code-block:: cpp
   :caption: include/l13_rosbot/dock_frame_node.hpp, lines 12 to 25
   :linenos:
   :lineno-start: 12
   :emphasize-lines: 4, 9-13

   class DockFrameNode : public rclcpp::Node {
     public:
       DockFrameNode()
           : rclcpp::Node{"dock_frame_node"}, static_broadcaster_{this} {
           broadcast_dock_frame();
       }

     private:
       void broadcast_dock_frame();
       tf2_ros::StaticTransformBroadcaster static_broadcaster_;
       static constexpr double dock_x_m_{2.0};
       static constexpr double dock_y_m_{-2.0};
       static constexpr double dock_yaw_rad_{std::numbers::pi / 2.0};
   };

#. **Method**, line 20: ``broadcast_dock_frame`` is a private method. It fills the dock's transform and sends it. The ``.cpp`` file defines it.
#. **Broadcaster**, line 21: ``static_broadcaster_`` is a data member, so it lives as long as the node. A broadcaster made inside the constructor would be destroyed when the constructor ends, and a reader that starts later would never get the dock.
#. **Pose**, lines 22 to 24: the dock's pose in ``odom``, chosen for this example (the comment above the class says so). Each is a ``static constexpr`` data member: one copy for the whole class, fixed when the code compiles. ``std::numbers::pi`` comes from ``<numbers>``, which the header includes.
#. **Constructor**, line 15: the initializer list builds the ``Node`` base with its name, then the broadcaster with ``this``, the node it publishes through. Line 16 then sends the dock once, because the dock never moves.

Fill the Message, Then Send It
""""""""""""""""""""""""""""""

The listing is ``src/dock_frame_node.cpp``. The numbers come from the class's members ``dock_x_m_`` (2.0), ``dock_y_m_`` (-2.0) and ``dock_yaw_rad_`` (:math:`\pi/2`).

.. code-block:: cpp
   :caption: src/dock_frame_node.cpp, lines 9 to 19
   :linenos:
   :lineno-start: 9
   :emphasize-lines: 2-3, 4-5, 6-7, 8-10, 11

   void DockFrameNode::broadcast_dock_frame() {
       geometry_msgs::msg::TransformStamped transform{};
       transform.header.stamp = now();
       transform.header.frame_id = "odom"; // the parent
       transform.child_frame_id = "dock";  // the child
       transform.transform.translation.x = dock_x_m_;
       transform.transform.translation.y = dock_y_m_;
       tf2::Quaternion rotation{};
       rotation.setRPY(0.0, 0.0, dock_yaw_rad_); // roll, pitch, yaw
       transform.transform.rotation = tf2::toMsg(rotation);
       static_broadcaster_.sendTransform(transform);

#. **Message**, lines 10 and 11: an empty message, stamped with the node's current time.
#. **Frames**, lines 12 and 13: the parent, ``odom``, and the new child frame, ``dock``.
#. **Translation**, lines 14 and 15: where the dock is in ``odom``: 2 m ahead and 2 m to the right, from the members ``dock_x_m_`` and ``dock_y_m_``. Its :math:`z` stays 0.
#. **Rotation**, lines 16 to 18: ``setRPY`` turns ``dock_yaw_rad_``, a 90° yaw, into a quaternion, and ``toMsg`` copies it into the message.
#. **Send**, line 19: the node publishes on ``/tf_static``, once, because the dock never moves.

toMsg Turns a tf2 Type into a Message
"""""""""""""""""""""""""""""""""""""

tf2 does its math with its own types. A message needs message types. ``tf2::toMsg`` converts one into the other. In ``dock_frame_node.cpp``:

.. code-block:: cpp
   :emphasize-lines: 3

   tf2::Quaternion rotation{};
   rotation.setRPY(0.0, 0.0, dock_yaw_rad_); // roll, pitch, yaw
   transform.transform.rotation = tf2::toMsg(rotation);

What it does, in ``tf2_geometry_msgs.hpp`` (ROS 2 Jazzy):

.. code-block:: cpp

   geometry_msgs::msg::Quaternion
   toMsg(const tf2::Quaternion & in)
   {
     geometry_msgs::msg::Quaternion out;
     out.w = in.getW();
     out.x = in.getX();
     out.y = in.getY();
     out.z = in.getZ();
     return out;
   }

- ``tf2::Quaternion`` is a tf2 class with math, such as ``setRPY``.
- ``geometry_msgs/msg/Quaternion`` is a message: four numbers, ``x``, ``y``, ``z`` and ``w``, that can go on a topic.
- ``toMsg`` copies the four numbers. For the dock: (0, 0, 0.707, 0.707).
- It comes from ``tf2_geometry_msgs``. ``tf2::fromMsg`` goes the other way.

Run It, and Check the Frame
"""""""""""""""""""""""""""

Start the simulation with RViz, then the node, then ask tf2 for the new frame:

.. code-block:: bash

   ros2 launch gp2_bringup gp2_sim.launch.py rviz:=true

.. code-block:: bash

   ros2 run l13_rosbot dock_frame_exe --ros-args -p use_sim_time:=true

.. code-block:: text

   static frame dock in odom: x 2 m, y -2 m, yaw 1.5708 rad

.. code-block:: bash

   ros2 run tf2_ros tf2_echo odom dock

.. code-block:: text

   At time 0.0
   - Translation: [2.000, -2.000, 0.000]
   - Rotation: in Quaternion (xyzw) [0.000, 0.000, 0.707, 0.707]
   - Rotation: in RPY (degree) [0.000, -0.000, 90.000]

- **Same numbers.** The node's log line and ``tf2_echo`` agree: 2 m, -2 m, 90°. The quaternion (0, 0, 0.707, 0.707) is :math:`\sin 45°` and :math:`\cos 45°`: a turn by 90° about :math:`z`.
- **At time 0.0.** The dock never changes. RViz keeps it after you stop the node with Ctrl+C: the next part explains why.
- **In the tree.** ``tf2_echo base_link dock`` works too.
- **In RViz.** With Fixed Frame ``odom``, the TF display shows ``dock``.

Static Frames Wait for Late Readers
"""""""""""""""""""""""""""""""""""

``tf2_echo``, started after the dock node, still gets the dock while the node runs. So does a listener node, written in the next section. RViz keeps showing ``dock`` after the node stops: static frames never time out. Three cases were run in the simulation with ``ros2 run tf2_ros tf2_echo base_link dock``. Each figure shows two time lines: when the dock node runs and when ``tf2_echo`` runs.

#. **tf2_echo starts first**, then the dock node.

   .. figure:: /_static/images/l13/late_listener_1.png
      :width: 70%
      :alt: Two horizontal time lines. The upper one, dock node, has an orange bar that starts about a third of the way along and runs to the right. The lower one, tf2_echo, has a teal bar that runs the whole width. A black bar under them starts where the orange bar starts. A check mark is followed by tf2_echo gets the dock.

      tf2_echo starts first.

   .. code-block:: text

      Waiting for transform base_link ->  dock: Invalid frame ID "dock" passed to canTransform argument source_frame - frame does not exist
      At time 13.448000000
      - Translation: [2.003, -1.997, 0.000]

   ``tf2_echo`` warns every second, then shows the dock as soon as the node sends it.

#. **The dock node runs**, then ``tf2_echo`` starts.

   .. figure:: /_static/images/l13/late_listener_2.png
      :width: 70%
      :alt: Two horizontal time lines. The upper one, dock node, has an orange bar that runs the whole width. The lower one, tf2_echo, has a teal bar that starts about a third of the way along and runs to the right. A black bar under them starts where the teal bar starts. A check mark is followed by tf2_echo gets the dock.

      tf2_echo starts after the dock node.

   .. code-block:: text

      At time 23.252000000
      - Translation: [2.003, -1.997, 0.000]
      - Rotation: in RPY (degree) [0.000, -0.000, 90.091]

   The dock was sent before ``tf2_echo`` started, and it still arrives: ``/tf_static`` keeps the last message.

#. **The dock node is stopped**, then ``tf2_echo`` starts.

   .. figure:: /_static/images/l13/late_listener_3.png
      :width: 70%
      :alt: Two horizontal time lines. The upper one, dock node, has a short orange bar at the left that ends about a third of the way along. The lower one, tf2_echo, has a teal bar that starts after the orange bar ends and runs to the right. There is no black bar. A cross is followed by tf2_echo never gets the dock.

      tf2_echo starts after the dock node has stopped.

   .. code-block:: text

      Waiting for transform base_link ->  dock: Invalid frame ID "dock" passed to canTransform argument source_frame - frame does not exist

   The stopped node took its last message with it, so ``tf2_echo`` never finds the dock.

The dock shows at (2.003, -1.997) instead of (2, -2) because ``tf2_echo`` reads it in ``base_link``, and the robot's pose in ``odom`` is a few millimeters off zero.

From the Command Line
^^^^^^^^^^^^^^^^^^^^^

You can also broadcast a static frame from the command line, with no code of your own.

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

- The parent is ``--frame-id``, the child ``--child-frame-id``.
- A position or angle you leave out is 0. This command gives no ``--z``, ``--roll`` or ``--pitch``, so all three are 0.
- Use it to try a frame, or for a fixed sensor in a launch file. ``gp2_sim.launch.py`` does this for ``logical_camera_link``.
- Write a node when the numbers come from somewhere else, such as a parameter or a computation.

Dynamic Broadcasters
--------------------

The dock never moves, so one message was enough. A frame that moves needs a new ``TransformStamped`` each time, with its own time.

A **dynamic broadcaster** sends them on ``/tf``, again and again. Nothing is kept for listeners that start later. Here, a camera mount that turns left and right on the robot.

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
     - about 18 messages a second, for each of the 4 wheels

A second node that sends ``base_link`` under another parent would break the tree, so our new frame goes **under** ``base_link``.

A Mount That Turns Left and Right
"""""""""""""""""""""""""""""""""

``pan_link`` is a camera mount on a motor that turns it left and right, so the robot can look around. It sits 0.25 m above ``base_link`` and moves with the robot. The numbers are chosen for this example: the ROSbot has no such mount.

.. figure:: /_static/images/l13/pan_mount.png
   :width: 100%
   :alt: On the left, a 3D view of the ROSbot as a see-through wireframe near the odom frame, with the axes of odom, base_link and pan_link. pan_link sits above the robot, turned to the left. On the right, three sliders: time t at 2.0 s, amplitude A at 60 degrees and period T at 8 s, a Play button, and a box with yaw equals A sine of 2 pi t over T, yaw equals 60.0 degrees and q equals (0, 0, 0.500, 0.866).

   ``pan_link`` at time 2 s, with an amplitude of 60° and a period of 8 s.

The yaw of ``pan_link`` in ``base_link`` follows

.. math::

   \text{yaw} = A \sin\frac{2\pi t}{T}

where :math:`A` is the **amplitude**, the largest turn to each side of straight ahead, and :math:`T` the **period**, the time for one full cycle: from straight ahead to the left, back through straight ahead to the right, and back. A bigger :math:`A` makes a wider sweep, and a smaller :math:`T` a faster one. The node uses :math:`A = 60°` and :math:`T = 8` s. At :math:`t = 2` s, the yaw is 60.0° and the quaternion is (0, 0, 0.500, 0.866). In the interactive slides, Play drives the robot forward at 0.03 m/s (chosen for this example) while the mount turns, so two transforms change at once: ``odom`` to ``base_link`` and ``base_link`` to ``pan_link``. The sliders set :math:`t`, :math:`A` and :math:`T`, and a card opens when you hover over amplitude or period.

Write a Dynamic Broadcaster
^^^^^^^^^^^^^^^^^^^^^^^^^^^

- The node holds one object of type ``tf2_ros::TransformBroadcaster``.
- A timer fires 20 times a second. Each time, the node fills a ``TransformStamped`` for ``pan_link``, under ``base_link``, stamped with the current time, and sends it with ``sendTransform``.

Coding the Turning Mount Together
"""""""""""""""""""""""""""""""""

Publish ``pan_link`` under ``base_link``, 20 times a second.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - | ``pan_frame_node.hpp``
       | ``pan_frame_node.cpp``
       | ``pan_frame_main.cpp``
   * - Node
     - ``pan_frame_node``
   * - Executable
     - ``pan_frame_exe``

- Nothing new in ``package.xml``: the same packages as the dock.
- The timer uses ``create_timer``, so it follows the simulation's clock, as the controllers' timers do.

The Header of the Turning Mount
"""""""""""""""""""""""""""""""

Three differences from the dock's header: another broadcaster, a timer, and parameters.

.. code-block:: cpp
   :caption: include/l13_rosbot/pan_frame_node.hpp, lines 21 to 35
   :linenos:
   :lineno-start: 21
   :emphasize-lines: 2-6, 11, 13-15

       PanFrameNode()
           : rclcpp::Node{"pan_frame_node"}, broadcaster_{this},
             timer_{create_timer(
                 std::chrono::milliseconds{50},
                 std::bind(&PanFrameNode::broadcast_pan_frame, this))} {
           declare_motion_parameters(); // amplitude_deg and period_s
       }

     private:
       void broadcast_pan_frame();
       tf2_ros::TransformBroadcaster broadcaster_;
       rclcpp::TimerBase::SharedPtr timer_;
       double amplitude_rad_{0.0}; // from the parameter amplitude_deg
       double period_s_{0.0};      // from the parameter period_s
       static constexpr double height_m_{0.25};

#. **Broadcaster**, line 31: a ``tf2_ros::TransformBroadcaster``. It sends on ``/tf``, not ``/tf_static``.
#. **Timer**, lines 23 to 25: ``create_timer`` calls ``broadcast_pan_frame`` every 50 ms, which is 20 times a second.
#. **Constructor**, lines 22 to 26: the initializer list builds the ``Node``, the broadcaster with ``this``, then the timer. The body declares the motion's parameters.
#. **Motion**, lines 33 to 35: the mount's motion. ``amplitude_rad_`` and ``period_s_`` are data members read from the parameters ``amplitude_deg`` and ``period_s``, so ``ros2 param set`` can change them while the node runs. ``height_m_`` (0.25) stays a constant, chosen for this example.

One Clock Reading per Transform
"""""""""""""""""""""""""""""""

.. code-block:: cpp
   :caption: src/pan_frame_node.cpp, lines 12 to 25
   :linenos:
   :lineno-start: 12
   :emphasize-lines: 2, 3-5, 6-9, 10-13, 14

   void PanFrameNode::broadcast_pan_frame() {
       const rclcpp::Time stamp{now()}; // one reading of the clock
       const double cycles{stamp.seconds() / period_s_};
       const double angle_rad{
           amplitude_rad_ * std::sin(2.0 * std::numbers::pi * cycles)};
       geometry_msgs::msg::TransformStamped transform{};
       transform.header.stamp = stamp;
       transform.header.frame_id = "base_link"; // the parent
       transform.child_frame_id = "pan_link";   // the child
       transform.transform.translation.z = height_m_;
       tf2::Quaternion rotation{};
       rotation.setRPY(0.0, 0.0, angle_rad); // roll, pitch, yaw
       transform.transform.rotation = tf2::toMsg(rotation);
       broadcaster_.sendTransform(transform);

#. **Clock**, line 13: one reading of the clock, kept in ``stamp``. The angle and the message both use it, so they agree.
#. **Angle**, lines 14 to 16: the yaw now, :math:`A \sin\frac{2\pi t}{T}`. :math:`A` and :math:`T` are the members ``amplitude_rad_`` and ``period_s_``.
#. **Frames**, lines 17 to 20: a new message with the same stamp. The parent is ``base_link``, the child ``pan_link``.
#. **Pose**, lines 21 to 24: ``height_m_`` (0.25 m) up, turned by the angle. ``setRPY`` makes the quaternion, and ``toMsg`` copies it in.
#. **Send**, line 25: the node publishes on ``/tf``. A timer calls this function every 50 ms, so the frame moves.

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

Start the node, then ask tf2 for ``pan_link`` in ``base_link``:

.. code-block:: bash

   ros2 run l13_rosbot pan_frame_exe --ros-args -p use_sim_time:=true

.. code-block:: bash

   ros2 run tf2_ros tf2_echo base_link pan_link

.. code-block:: text

   At time 105.552000000
   - Translation: [0.000, 0.000, 0.250]
   - Rotation: in RPY (degree) [0.000, -0.000, 56.324]

- **The formula agrees.** 105.552 s / 8 s = 13.194 cycles, and 60° × sin(2π × 13.194) = 56.32°: the printed yaw.
- **About 55 a second.** ``ros2 topic hz /tf`` counts about 55 messages a second: the mount's 20, plus the ``ekf``'s and the wheels'.
- **Chains work.** ``tf2_echo odom pan_link`` turns and moves with the robot.

Change the Motion While It Runs
"""""""""""""""""""""""""""""""

``pan_frame_node`` reads its motion from two parameters, ``amplitude_deg`` (60 at start) and ``period_s`` (8). A parameter callback checks each new value, then stores it. The next ``broadcast_pan_frame`` uses the stored value, so ``ros2 param set`` changes the motion while the node runs. In a second terminal:

.. code-block:: bash

   ros2 param set /pan_frame_node amplitude_deg 30.0

.. code-block:: text

   Set parameter successful

The mount turns 30° to each side, and the node logs the new value.

.. code-block:: bash

   ros2 param set /pan_frame_node period_s 4.0

.. code-block:: text

   Set parameter successful

One cycle takes 4 s. The mount jumps once: its angle is :math:`A \sin\frac{2\pi t}{T}`, and :math:`t` is the clock's time, so a new :math:`T` changes the angle at once.

.. code-block:: bash

   ros2 param set /pan_frame_node amplitude_deg 120.0

.. code-block:: text

   Setting parameter failed: amplitude_deg must be from 0 to 90

The value is out of range, so the callback rejects it. The amplitude stays 30.

The parameter is a double. Write the value with a decimal point: ``ros2 param set /pan_frame_node amplitude_deg 30`` gives an integer, and the node answers ``Setting parameter failed: Wrong parameter type, parameter {amplitude_deg} is of type {double}, setting it to {integer} is not allowed.`` (measured on the node alone).

When the Broadcaster Stops
""""""""""""""""""""""""""

A dynamic frame needs its node. When the node stops, ``tf2_echo`` shows two things, depending on when it started.

#. **tf2_echo runs**, then the mount node stops. ``tf2_echo odom pan_link`` prints the last transform, with the same time, again and again. Nothing warns you. With the course RViz setup, RViz grays ``pan_link`` out after 5 s and hides it after 15 s:

   .. code-block:: text

      At time 231.852000000
      - Translation: [1.680, 0.000, 0.250]
      At time 231.852000000
      - Translation: [1.680, 0.000, 0.250]

#. **The mount node stops**, then ``tf2_echo base_link pan_link`` starts. It never finds ``pan_link``:

   .. code-block:: text

      Waiting for transform base_link ->  pan_link: Invalid frame ID "pan_link" passed to canTransform argument source_frame - frame does not exist

   ``/tf`` keeps no old messages for late readers, unlike ``/tf_static``.

.. admonition:: Check the time
   :class: warning

   Check the **time** that a lookup returns: a transform that stopped changing can look right.

Listening for Transforms
------------------------

A **listener** reads the frame tree that the broadcasters publish. A node uses one when its data is in one frame and it needs that data in another. This section finds the dock in ``base_link``, and the lidar's nearest point in ``odom``.

Look Up a Transform
^^^^^^^^^^^^^^^^^^^

A node asks its buffer one question: where is one frame in another, at one time? Four steps set up a listener, in the order the dock listener's code takes them:

.. figure:: /_static/images/l13/listener_steps.png
   :width: 100%
   :alt: A flowchart of four boxes joined left to right by arrows. 1, Buffer, tf2_ros::Buffer: keeps 10 s of history per frame, back from its newest transform. 2, Listener, tf2_ros::TransformListener: subscribes to /tf and /tf_static, and fills the buffer. 3, Timer, create_timer: calls your lookup function, here once a second. 4, Lookup, in a green box, lookupTransform(target, source, time): gives the source's pose in the target, or throws if it cannot.

   The four steps that set up a listener.

#. **Buffer.** A ``tf2_ros::Buffer`` keeps 10 s of history per frame, back from its newest transform.
#. **Listener.** A ``tf2_ros::TransformListener`` subscribes to ``/tf`` and ``/tf_static``, and fills the buffer.
#. **Timer.** ``create_timer`` calls your lookup function, here once a second.
#. **Lookup.** ``lookupTransform(target, source, time)`` gives the source's pose in the target, or throws if it cannot.

.. admonition:: A listener is tf2_echo inside your program
   :class: important

   - ``ros2 run tf2_ros tf2_echo base_link dock`` asks tf2, from a terminal, where ``dock`` is in ``base_link``, and prints the answer.
   - A listener asks the same question from your node, with ``lookupTransform("base_link", "dock", time)``, and hands the answer to your code.

Target Frame and Source Frame
"""""""""""""""""""""""""""""

``lookupTransform(target, source, time)`` gives the source's pose in the target. Swap the two, and you get the inverse.

.. figure:: /_static/images/l13/target_source_3d.png
   :width: 100%
   :alt: Left, a 3D view of a floor grid of 1 meter squares. The odom frame is at the left, the base_link frame of the small see-through ROSbot is 1 square to its right, and the dock frame is 1 square further right and 2 squares toward the viewer. Each frame has red, green and blue axes. A thin teal line joins base_link to the dock. Right, two buttons, dock in base_link (picked) and base_link in dock. A box reads lookupTransform("base_link", "dock", ...), (x, y) = (1.00, -2.00) m, yaw of dock in base_link: 90.0°. The dock is 1 m ahead of the robot and 2 m to its right. A second box reads: Chosen for this example: the robot at (1, 0) in odom, facing along x. One grid square is 1 m. The numbers are measured along the target's axes.

   ``lookupTransform("base_link", "dock", ...)``: the line goes from the target, ``base_link``, to the source, ``dock``. One grid square is 1 m.

The robot's pose is chosen for this example, so the numbers come out round: the robot is at (1, 0) m in ``odom``, facing along :math:`x`, and the dock is at (2, -2) m, where the dock node puts it. The numbers are measured along the **target's** axes:

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - Call
     - (x, y) in m
     - Yaw
   * - ``lookupTransform("base_link", "dock", ...)``
     - (1.00, -2.00)
     - 90.0° (the dock in ``base_link``)
   * - ``lookupTransform("dock", "base_link", ...)``
     - (2.00, 1.00)
     - -90.0° (``base_link`` in the dock)

- **The dock in base_link.** The dock is 1 m ahead of the robot and 2 m to its right.
- **base_link in the dock.** The dock faces along :math:`y` of ``odom``, so the robot is 2 m ahead of the dock and 1 m to its left.

The robot and the dock face different ways, so the inverse is not just the first answer with its signs changed. In the interactive slides, two buttons switch between the two calls.

Coding the Dock Listener Together
"""""""""""""""""""""""""""""""""

Ask tf2 every second where ``dock`` is, as the robot sees it.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - | ``dock_listener_node.hpp``
       | ``dock_listener_node.cpp``
       | ``dock_listener_main.cpp``
   * - Node
     - ``dock_listener_node``
   * - Executable
     - ``dock_listener_exe``

- **Two names only.** The node knows ``base_link`` and ``dock``. tf2 finds the numbers.
- **Other terminals.** The simulation and the dock node run there.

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

- Lines 17 and 25: ``buffer_`` keeps the transforms. It reads time from the node's clock, ``get_clock()``.
- Lines 18 and 26: ``listener_`` fills ``buffer_``. It is declared after it, so C++ builds it after it.
- Lines 19 to 21: the timer calls ``look_up_dock`` once a second.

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

``dock_listener_node.cpp``, step by step:

- Lines 13 to 16: target ``base_link``, source ``dock``, at the latest time both have.
- Lines 12 and 17 to 21: if tf2 cannot answer, it throws. The node logs a warning and asks again in 1 s.
- Lines 22 to 27: the node prints where the dock is in ``base_link``, in meters.

How tf2 Answers a Lookup
""""""""""""""""""""""""

.. admonition:: Buffer and transform listener
   :class: tip

   The **buffer** stores every transform that arrives: by default, 10 s per frame, back from its newest one. The **transform listener** subscribes to ``/tf`` and ``/tf_static`` and fills the buffer.

.. figure:: /_static/images/l13/lookup_flowchart.png
   :width: 100%
   :alt: A flowchart. At the top, Your node calls lookupTransform(target, source, time). Three checks follow, one under the other. Do both frames exist? No leads right to LookupException. Are they joined in one tree? No leads to ConnectivityException. Is the time inside the last 10 s? No leads to ExtrapolationException. The three exceptions are in red boxes. Yes after the third check leads to a green box: tf2 multiplies the transforms on the path, and your node gets the source's pose in the target. A note beside it says: between two stored times, tf2 interpolates.

   How tf2 answers ``lookupTransform``.

tf2 checks three things, in this order, and throws a different exception for each one that fails:

#. **Do both frames exist?** If not, ``LookupException``.
#. **Are they joined in one tree?** If not, ``ConnectivityException``.
#. **Is the time inside the last 10 s?** If not, ``ExtrapolationException``.

If all three pass, tf2 multiplies the transforms on the path, and your node gets the source's pose in the target. Between two stored times, tf2 interpolates.

Which Times the Buffer Can Answer
"""""""""""""""""""""""""""""""""

The buffer keeps 10 s of each frame, back from its newest transform. That newest transform is the newest stamp of that frame, not the clock's time. In the interactive slides, Play runs the clock, and one moment passes through the buffer.

.. figure:: /_static/images/l13/buffer_times.png
   :width: 100%
   :alt: A time line from left to right. A light teal box, labeled the buffer, runs from 10 s ago to now and holds a row of teal dots. A green vertical line, labeled the moment you ask about, stands inside the box between two dots, which are drawn larger. The axis is labeled time.

   The moment you ask about, inside the buffer, between two stored transforms.

One dot stands for 10 transforms: the simulation sends 20 a second. The moment you ask about is in one of three places:

- **In the future.** Newer than the newest transform: ``ExtrapolationException``, or wait with a timeout.
- **In the buffer.** tf2 interpolates between the transforms just before and just after.
- **Dropped.** 10 s older than the newest: ``ExtrapolationException``.

The Time You Ask For Picks the Case
"""""""""""""""""""""""""""""""""""

The third argument of ``lookupTransform`` is the time you ask for, and its value decides which of the three cases you get. A fourth argument, a timeout, lets the call wait. A call that cannot answer throws ``tf2::ExtrapolationException``.

.. code-block:: cpp

   // 1. the newest time both frames have
   buffer_.lookupTransform("odom", "laser",
                           tf2::TimePointZero);
   // 2. the scan's own time
   const rclcpp::Time stamp{scan.header.stamp};
   buffer_.lookupTransform("odom", "laser", stamp);
   // 3. the scan's time, waiting up to 0.1 s
   buffer_.lookupTransform("odom", "laser", stamp,
       rclcpp::Duration::from_seconds(0.1));

#. **Call 1.** ``tf2::TimePointZero`` asks for the newest time both frames have, so it is always **in the buffer**. That time can lag by up to 50 ms, plus the time a message takes to arrive: ``base_link`` arrives every 0.05 s (20 times a second), and ``base_link`` to ``laser`` is static.
#. **Call 2.** ``stamp`` is when the lidar took the scan. The transform for that moment comes from another node, the ``ekf``, and can arrive after the scan does: until then the buffer's newest ``base_link`` is older than the stamp, so the stamp is **in the future** for the buffer. A stamp more than 10 s older than the newest transform was **dropped**. Both cases throw ``tf2::ExtrapolationException``.
#. **Call 3.** The same stamp, with a 0.1 s timeout. If the stamp is **in the future** for the buffer, the call waits up to 0.1 s for it, then throws if it never came. Otherwise, it acts like call 2.

Call 1 answers whenever both frames are in the buffer, so the dock listener uses it. A sensor's data belongs to its own time, so a node that moves a scan point asks for the scan's stamp, as in calls 2 and 3.

How tf2 Interpolates
""""""""""""""""""""

The time you ask for is usually a sensor's stamp, such as the scan's in call 2. The lidar and the ``ekf`` stamp at their own ticks, so that moment falls between two transforms: tf2 takes the one stamped just before and the one just after, and assumes the robot moved steadily between them. In this example, chosen for the numbers, ``base_link`` is stored at 2.20 s (x 1.00 m, heading 10.0°) and at 2.25 s (x 1.02 m, heading 11.0°), and a node asks for 2.23 s:

#. **How far along.** 2.23 s is 0.03 s after 2.20 s, in a 0.05 s gap: 0.03 / 0.05 = 0.6 of the way.
#. **Position.** 0.6 of the way from 1.00 m to 1.02 m: 1.00 + 0.6 × 0.02 = 1.012 m.
#. **Heading.** 0.6 of the way from 10.0° to 11.0°: 10.0 + 0.6 × 1.0 = 10.6°.

tf2 moves the position along a straight line and turns the rotation at a steady rate (slerp). The robot of the example drives at 0.4 m/s and turns at 20°/s; 0.05 s is the gap between two of the 20 transforms a second.

A Missing Frame, Then the Dock
""""""""""""""""""""""""""""""

Start the listener. In another terminal, the dock node (``dock_frame_exe``) starts 5 s later:

.. code-block:: bash

   ros2 run l13_rosbot dock_listener_exe --ros-args -p use_sim_time:=true

.. code-block:: text

   no transform yet: "dock" passed to lookupTransform
   argument source_frame does not exist.
   dock in base_link: x 2.00 m, y -2.00 m
   dock in base_link: x 2.00 m, y -2.00 m

- **No crash.** The exception is caught. The node warns, then asks again a second later.
- **At the start.** The robot stands at ``odom``'s origin, facing :math:`x`, so the dock reads (2, -2).
- **After driving.** At (1.68, 0), facing 77.7°, the same node prints ``x -1.89 m, y -0.74 m``.

The first message is folded here. The terminal prints it on one line.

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

A node without ``use_sim_time`` stamps its transforms with the computer's clock, while the rest of the tree uses Gazebo's. A lookup then fails:

.. code-block:: text

   Lookup would require extrapolation into the past.
   Requested time 125.048000 but the earliest data is at time 1795584125.858243,
   when looking up transform from frame [pan_link]

- **Two clocks.** The simulation asks for 125 s. The data starts at 1795584125 s: a date, 25 November 2026.
- **The culprit.** The message names ``pan_link``: its broadcaster ran without ``use_sim_time``.
- **The fix.** Set ``use_sim_time`` for every node of one simulation, as ``l13_launch.py`` does.

Use a Transform
^^^^^^^^^^^^^^^

A lookup says where a frame is. More often, you have a point, such as a lidar return, and you need it in another frame.

How a Lidar Sees
""""""""""""""""

The lidar on the ROSbot turns and sends out beams in every direction. Each beam returns the distance to what it hits. One full turn is one ``/scan`` message.

One beam at a time: the lidar measures one direction, then the next, as it turns from :math:`-180^\circ` to :math:`+180^\circ` around ``laser``'s :math:`z`. In the simulation, each beam reads 0.05 to 30 m. The table compares the simulation with the real Slamtec RPLIDAR S2 [6]_:

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * -
     - Simulation
     - Real S2 [6]_
   * - Turns a second
     - about 10
     - 10
   * - Beams a turn
     - 3000
     - about 3,200
   * - One beam every
     - 0.12°
     - 0.1125°

The simulation's 10 comes from ``ros2 topic hz /scan``, which gave 9.6 to 9.9 scans a second. In the interactive slides, a 3D view of the patrol hall shows the beams. Play turns one beam around slowly (one turn in 12 s, 1/120 of the real speed), and each beam stops at a wall, a door or a crate. Zoom in flies close to the lidar, and Robot model shows the ROSbot in its real colors.

The LaserScan Message
"""""""""""""""""""""

Each turn arrives on ``/scan`` as one ``sensor_msgs/msg/LaserScan``. These are its fields, from ``ros2 interface show sensor_msgs/msg/LaserScan``, with the comments left out and the nesting shown as indentation:

.. code-block:: text

   std_msgs/Header header
     builtin_interfaces/Time stamp
       int32 sec
       uint32 nanosec
     string frame_id
   float32 angle_min
   float32 angle_max
   float32 angle_increment
   float32 time_increment
   float32 scan_time
   float32 range_min
   float32 range_max
   float32[] ranges
   float32[] intensities

The values below are one measured message (``ros2 topic echo --once --no-arr /scan``, with the simulation running):

.. code-block:: text

   header:
     stamp:
       sec: 10
       nanosec: 800000000
     frame_id: laser
   angle_min: -3.1415927410125732
   angle_max: 3.1415927410125732
   angle_increment: 0.002095093484967947
   time_increment: 0.0
   scan_time: 0.0
   range_min: 0.05000000074505806
   range_max: 30.0
   ranges: '<sequence type: float, length: 3000>'
   intensities: '<sequence type: float, length: 3000>'

- **Header.** ``stamp`` is when the scan was taken (10.8 s of simulated time in the measured message). ``frame_id`` is ``laser``: every range is measured in that frame.
- **Angles.** The first and last beam, :math:`-3.1416` and :math:`+3.1416` rad, and the step between beams, 0.002095 rad (0.12°). The message says the angles are "measured around the positive Z axis (counterclockwise, if Z is up) with zero angle being forward along the x axis".
- **Timing.** The time between two beams and between two scans. The simulation sends 0 for both: it measures a whole turn at once. ``ros2 topic hz /scan`` gives about 10 scans a second.
- **Limits.** 0.05 to 30 m. A range outside them is no hit: the message says such values "should be discarded".
- **Ranges.** 3000 numbers, one per beam, in meters. Beam :math:`i` points at ``angle_min`` + :math:`i` × ``angle_increment``.
- **Intensities.** 3000 numbers too: how strongly each beam came back, in the device's own units.

In the interactive slides, a 3D view of the lidar, in ``laser``, shows each step's fields on it: the frame and the stamp; the turn from :math:`-180°` to :math:`+180°` counterclockwise about :math:`z`, with one 0.12° step drawn larger (``angle_min`` and ``angle_max`` point the same way, along :math:`-x`); the two zero times; the 0.05 m ring just outside the lidar, with ``range_max`` far outside the view; and the measured beam 148, 1.91 m long, for the ranges and the intensities.

In the interactive slides, a click on a step lights up its lines in the message.

Moving a Point by Hand
""""""""""""""""""""""

The lidar sees a point at (-1.82, -0.58) m in ``laser``. Three steps carry it to ``odom``.

#. **In** ``laser``: the lidar's numbers. The lidar measures 1.91 m along a beam at -162.2°: the point is at (-1.82, -0.58, 0) m in ``laser``, arrow 1. The frame's :math:`x` points backward, so the point is ahead of the robot, to its left.
#. **To** ``base_link``: four URDF links. From the URDF: ``body_link`` 0.0425 m up (2a), ``cover_link`` 0.0603 m up (2b), ``rplidar_link`` 0.02 m ahead (2c), ``laser`` 0.0285 m up, turned 180° (2d). Together: turn 180°, add (0.020, 0, 0.131), since 0.0425 + 0.0603 + 0.0285 = 0.131. With 1, they give the point in ``base_link``: (1.84, 0.58, 0.13) m.
#. **To** ``odom``: odometry. Odometry puts ``base_link`` at (1.680, 0, 0) m in ``odom``, turned 77.7° (3). Turn the point by 77.7°, then add (1.680, 0, 0) m: 3, 2 and 1 give the point in ``odom``, (1.50, 1.92, 0.13) m. The wall's face is at y = 1.95 m.

.. figure:: /_static/images/l13/point_chain_links_3d.png
   :width: 100%
   :alt: Left, the three steps with the second open: From the URDF, body_link 0.0425 m up (2a), cover_link 0.0603 m up (2b), rplidar_link 0.02 m ahead (2c), laser 0.0285 m up, turned 180 degrees (2d); together, turn 180 degrees, add (0.020, 0, 0.131); with 1, they give the point, (1.84, 0.58, 0.13) m. Right, a close 3D view of the see-through ROSbot from its right side, with small axes for base_link, body_link, cover_link, rplidar_link and laser stacked up its middle, violet arrows tagged 2a to 2d between them, a violet dotted arrow tagged 1 from laser toward the point, and a green dotted arrow with a question mark from base_link toward the point.

   Step 2, up close: the four links of the URDF between ``base_link`` and ``laser``.

.. figure:: /_static/images/l13/point_chain_3d.png
   :width: 100%
   :alt: Left, the three steps with the third open: odometry puts base_link at (1.680, 0, 0) m in odom, turned 77.7 degrees (3); turn the point by 77.7 degrees, then add (1.680, 0, 0) m; 3, 2 and 1 give the point, (1.50, 1.92, 0.13) m; the wall's face is at y = 1.95 m. Right, a 3D view of the hall with the odom frame at the front left, the see-through ROSbot at the right with its laser and base_link frames, and an orange point on a gray wall. Violet dotted arrows, tagged 1, 2 and 3, join laser to the point (1), base_link to laser (2) and odom to base_link (3). A green dotted arrow tagged with a question mark joins odom to the point.

   Step 3: the frames and transforms that carry the point to ``odom``. Violet arrows are known, and the green arrow is computed from them.

In the interactive slides, the three steps start closed; a click opens one, and the 3D view draws the frames it uses and the arrows that join them. Step 2 looks at the robot up close.

Coding the Nearest Point Together
"""""""""""""""""""""""""""""""""

The node finds the obstacle nearest to the lidar in each scan and asks tf2 where it is in ``odom``, the frame fixed to the room. In ``odom``, the obstacle keeps its numbers while the robot drives.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - | ``nearest_point_node.hpp``
       | ``nearest_point_node.cpp``
       | ``nearest_point_main.cpp``
   * - Node
     - ``nearest_point_node``
   * - Executable
     - ``nearest_point_exe``

#. **Find the nearest return.** Keep the smallest of the 3000 ranges in a ``/scan`` message. Skip ``inf`` (no hit) and ranges of 0.3 m or less (the robot's own body: 22 beams hit it, 0.05 to 0.083 m away, measured in the simulation).
#. **Make it a point.** Range :math:`r` and beam angle :math:`\theta` give :math:`x = r\cos\theta`, :math:`y = r\sin\theta` in ``laser``, at the scan's time.
#. **Move it to** ``odom``. tf2 applies the robot's pose at the scan's time and the lidar's mounting (0.020 m ahead, turned 180°), not the node.

The Class's Three Data Members
""""""""""""""""""""""""""""""

``nearest_point_node.hpp``, the private part: one callback and three members, each with its own job.

.. code-block:: cpp
   :caption: include/l13_rosbot/nearest_point_node.hpp, lines 25 to 31
   :linenos:
   :lineno-start: 25

     private:
       void scan_callback(const sensor_msgs::msg::LaserScan &scan);
       tf2_ros::Buffer buffer_;              // keeps the transforms
       tf2_ros::TransformListener listener_; // fills the buffer
       rclcpp::Subscription<sensor_msgs::msg::LaserScan>::SharedPtr
           scan_subscription_;
   };

- Line 26: ``scan_callback`` runs once per scan and does the work; ``nearest_point_node.cpp`` defines it (Steps 1 to 4).
- Line 27: ``buffer_`` keeps every transform the node hears, 10 s of them per frame (the default), so it can answer for a past time.
- Line 28: ``listener_`` subscribes to ``/tf`` and ``/tf_static`` and puts each transform in ``buffer_``.
- Lines 29 and 30: ``scan_subscription_`` receives the ``/scan`` messages of the lidar.

The Constructor Builds Them
"""""""""""""""""""""""""""

Each step below says what the constructor sets up.

.. code-block:: cpp
   :caption: include/l13_rosbot/nearest_point_node.hpp, lines 14 to 23
   :linenos:
   :lineno-start: 14

   class NearestPointNode : public rclcpp::Node {
     public:
       NearestPointNode()
           : rclcpp::Node{"nearest_point_node"}, buffer_{get_clock()},
             listener_{buffer_},
             scan_subscription_{
                 create_subscription<sensor_msgs::msg::LaserScan>(
                     "scan", rclcpp::SensorDataQoS{},
                     std::bind(&NearestPointNode::scan_callback, this,
                               std::placeholders::_1))} {}

- Lines 14 to 17: a ``NearestPointNode`` is an ``rclcpp::Node`` named ``nearest_point_node``.
- Line 17: ``buffer_`` gets the node's clock: it reads time the way the node does, simulated time here.
- Line 18: ``listener_`` gets the buffer it fills. It needs ``buffer_`` to exist first: it is declared after it.
- Lines 19 to 21: subscribe to ``/scan``. ``rclcpp::SensorDataQoS`` is the QoS for sensor streams: best effort (a lost message is not sent again), keep the last 5 messages.
- Lines 22 and 23: ``std::bind`` makes each message call ``scan_callback`` on this node; ``_1`` is the message.

Step 1: Test Every Beam
"""""""""""""""""""""""

``nearest_point_node.cpp``: the callback looks at the range of every beam and keeps the ones that count.

.. code-block:: cpp
   :caption: src/nearest_point_node.cpp, lines 20 to 29
   :linenos:
   :lineno-start: 20

   void NearestPointNode::scan_callback(
       const sensor_msgs::msg::LaserScan &scan) {
       // The nearest return. A beam that hit nothing is inf: it is not a
       // distance. A return closer than robot_reach_m hit the robot.
       double nearest_m{std::numeric_limits<double>::infinity()};
       double angle_rad{0.0};
       for (std::size_t i{0}; i < scan.ranges.size(); ++i) {
           const double range_m{scan.ranges[i]};
           if (std::isfinite(range_m) && range_m > robot_reach_m &&
               range_m < nearest_m) {

- Lines 20 and 21: ``scan_callback`` gets one ``LaserScan``: about 3000 ranges, one per beam, all measured in the lidar's frame.
- Lines 24 and 25: ``nearest_m`` starts at infinity, so the first real range is nearer. ``angle_rad`` will hold the nearest beam's angle.
- Lines 26 and 27: ``i`` counts the beams; ``range_m`` is beam ``i``'s range, in meters.
- Lines 28 and 29: a range counts if it is finite (``inf``: the beam hit nothing), beyond ``robot_reach_m`` (0.3 m, a constant near the top of ``nearest_point_node.cpp``, above the lines shown: closer returns hit the robot), and nearer than the best so far.

Step 2: Keep the Nearest Beam
"""""""""""""""""""""""""""""

A beam that passes the test becomes the nearest so far. After the loop, the nearest return is known, or the scan had none.

.. code-block:: cpp
   :caption: src/nearest_point_node.cpp, lines 30 to 37
   :linenos:
   :lineno-start: 30

               nearest_m = range_m;
               angle_rad = scan.angle_min +
                           static_cast<double>(i) * scan.angle_increment;
           }
       }
       if (!std::isfinite(nearest_m)) {
           return; // no return in this scan
       }

- Line 30: keep its range, the nearest so far.
- Lines 31 and 32: keep its angle: the beam's direction in ``laser``, counterclockwise from :math:`x`. Beam ``i`` is ``i`` steps past ``angle_min`` (the figure below).
- Lines 35 to 37: if no beam hit anything, ``nearest_m`` is still infinity: there is no point to move, and the callback returns.

.. figure:: /_static/images/l13/scan_angle.png
   :width: 40%
   :alt: The laser frame seen from above, x to the right in red and y up in green. A teal arrow from the origin runs left along minus x, tagged A. A second teal arrow runs from the origin down and to the left, tagged B. A small arc with tick marks, tagged C, joins the two arrows, going counterclockwise from A to B.

   The beam angle. A: beam 0, at ``angle_min`` = -180°, along -x of ``laser``. B: beam ``i``, at ``angle_min + i * angle_increment``, counterclockwise from :math:`x`. C: ``i`` steps of 0.12°, drawn larger.

Step 3: Make It a Point in laser
""""""""""""""""""""""""""""""""

Lines 41 and 42 turn the nearest range and angle into a point; a ``PointStamped`` holds it with its frame and time.

.. code-block:: cpp
   :caption: src/nearest_point_node.cpp, lines 38 to 42
   :linenos:
   :lineno-start: 38

       // The point in the lidar's frame, at the time of the scan.
       geometry_msgs::msg::PointStamped in_laser{};
       in_laser.header = scan.header; // frame laser, the scan's stamp
       in_laser.point.x = nearest_m * std::cos(angle_rad);
       in_laser.point.y = nearest_m * std::sin(angle_rad);

- Line 39: a ``geometry_msgs::msg::PointStamped``: a point and a header, which names the point's frame and time.
- Line 40: the scan's own header: frame ``laser``, the time of the scan. tf2 reads both.
- Lines 41 and 42: the range :math:`r` and angle :math:`\theta` become :math:`x = r\cos\theta` and :math:`y = r\sin\theta` in ``laser``. :math:`z` stays 0: the lidar scans a plane.

.. figure:: /_static/images/l13/point_polar_3d.png
   :width: 70%
   :alt: A 3D view of the hall from above, on a floor grid. At the right, the small ROSbot with its laser frame: a green y axis, a red x axis and a blue z axis. An orange line labeled r = 1.91 m runs from the laser frame down and to the left to an orange dot at the foot of a gray wall. An arc from the red x axis, going the long way round below the robot, is labeled theta = -162.2 degrees. Dashed lines from the dot are labeled x = -1.82, along the vertical, and y = -0.58, along the horizontal.

   The point of "Moving a Point by Hand", seen from above: :math:`r = 1.91` m, :math:`\theta = -162.2°`.

Step 4: Move It to odom
"""""""""""""""""""""""

tf2 does the arithmetic of "Moving a Point by Hand": it chains the transforms from the point's frame to ``odom``.

.. code-block:: cpp
   :caption: src/nearest_point_node.cpp, lines 43 to 58
   :linenos:
   :lineno-start: 43

       try {
           // Wait at most 0.1 s for the robot's pose at that time.
           const auto in_odom{buffer_.transform(
               in_laser, "odom", tf2::durationFromSec(0.1))};
           RCLCPP_INFO_STREAM_THROTTLE(
               get_logger(), *get_clock(), 1000,
               std::fixed << std::setprecision(2) << "nearest point: "
                          << in_laser.header.frame_id << " ("
                          << in_laser.point.x << ", "
                          << in_laser.point.y << "), odom ("
                          << in_odom.point.x << ", " << in_odom.point.y
                          << ")");
       } catch (const tf2::TransformException &error) {
           RCLCPP_WARN_STREAM(get_logger(),
                              "point dropped: " << error.what());
       }

- Lines 45 and 46: ``transform`` returns the point in ``odom``: it looks up the point's frame, ``laser``, in ``odom`` at the header's time and multiplies.
- Line 46: the robot's pose at the scan's time may not be in the buffer yet: wait at most 0.1 s for it.
- Lines 47 to 54: print the point in ``laser`` and in ``odom``, at most once a second (``THROTTLE``, 1000 ms).
- Lines 43 and 55 to 57: if tf2 cannot answer in time, it throws an exception (line 55): warn, drop this point, and wait for the next scan.

Step 5: Run It
""""""""""""""

In one terminal, start the simulation. In a second one, run the node on the simulation's clock:

.. code-block:: bash

   ros2 launch gp2_bringup gp2_sim.launch.py rviz:=true

.. code-block:: bash

   ros2 run l13_rosbot nearest_point_exe --ros-args -p use_sim_time:=true

.. code-block:: text

   point dropped: Lookup would require extrapolation into the past.
     Requested time 354.200000 but the earliest data is at time 354.204000, ...
   nearest point: laser (-1.83, -0.56), odom (1.52, 1.92)
   nearest point: laser (-1.81, -0.58), odom (1.51, 1.91)

The log prefixes are cut, and the long warning is broken after its first sentence. The run is measured, in the simulation's patrol world.

- **First scans dropped.** The node's buffer fills from the moment it starts, so the first scans are older than its earliest transform. The ``catch`` warns.
- **Then once a second.** The node prints at most one line a second (``THROTTLE``, 1000 ms), even at about 10 scans a second.
- **Why it moves.** Gazebo adds Gaussian noise to each range. The standard deviation is :math:`\sigma` = 1.5 cm, from the S2 model in ``slamtec_rplidar.urdf.xacro`` of Husarion's ``husarion_components_description``. Many beams on the flat wall are almost as short, so the noise picks the nearest.

Right Frame, Wrong Frame
""""""""""""""""""""""""

Line 40 of ``nearest_point_node.cpp`` copies the scan's header, so tf2 knows the numbers were measured in ``laser``. A header that names another frame moves the same numbers with that frame's transforms.

- **Right:** ``in_laser.header = scan.header;``. In ``odom``: (1.50, 1.92) m. tf2 turns the point by ``laser``'s 180°, then by the robot's pose: it lands on the wall, whose face is at y = 1.95 m.
- **Wrong:** if the code wrote ``in_laser.header.frame_id = "base_link";``. In ``odom``: (1.86, -1.90) m. tf2 skips ``laser``'s 180° turn: the point lands behind the robot, in the empty hall. No error: ``base_link`` exists, so tf2 cannot tell.

.. figure:: /_static/images/l13/wrong_frame_3d.png
   :width: 100%
   :alt: Two 3D views of the hall from behind the see-through ROSbot, which stands in the middle of the floor grid. Left, the laser frame is drawn on the robot, and a dashed line goes left to a green point at the foot of a gray wall. Right, the base_link frame is drawn on the robot, and a dashed line goes right to a red point on the empty floor.

   Left, the right case: the header names ``laser``, and the point is on the wall. Right, the wrong case: the header names ``base_link``, and the point lands in the empty hall.

In the interactive slides, two buttons switch between the right and the wrong case.

KDL Frames
^^^^^^^^^^

So far, tf2 found the transforms and multiplied them for the node. KDL, the Kinematics and Dynamics Library, gives a node that math as C++ types: a ``KDL::Frame`` holds one transform, and ``*`` chains two frames or moves a point. This part rebuilds the nearest-point node with KDL: it reads the URDF and the odometry itself, multiplies the frames in its own code, and gets the same point in ``odom``, with no listener.

A KDL Frame Is a Transform
""""""""""""""""""""""""""

**The goal:** where a lidar point on the wall is in ``odom``. Odometry gives ``base_link`` in ``odom``, and the URDF gives ``laser`` in ``base_link``. KDL [4]_ stores each as a ``KDL::Frame``: their product is ``laser`` in ``odom``, which moves the point. A node turns poses into frames, multiplies them, and turns the result back into a pose.

The robot's pose here is chosen for this example, so the numbers come out round: ``base_link`` at (1, 1) m in ``odom``, turned 90°. ``laser`` in ``base_link`` is the URDF's. In the math below, :math:`{}^{A}T_{B}` is the pose of frame :math:`B` in frame :math:`A`.

#. **Pose to frame.** The odometry gives ``base_link`` in ``odom`` (arrow 1 in the figure) as a pose: position (1.00, 1.00, 0.00) m, orientation (0, 0, 0.707, 0.707), a 90° turn. ``KDL::Frame`` takes it as a rotation :math:`M_1` (a ``KDL::Rotation``) and a position :math:`p_1` (a ``KDL::Vector``). The URDF gives ``laser`` in ``base_link`` (arrow 2) as a frame: :math:`p_2` = (0.02, 0.00, 0.13) m, rounded from the matrix below, and :math:`M_2` a 180° turn:

   .. math::

      {}^{\text{base\_link}}T_{\text{laser}} = \left[\begin{array}{ccc|c} -1 & 0 & 0 & 0.020 \\ 0 & -1 & 0 & 0 \\ 0 & 0 & 1 & 0.131 \\ \hline 0 & 0 & 0 & 1 \end{array}\right]

#. **Frame × frame.** Two transforms in a row make one:

   .. math::

      {}^{\text{odom}}T_{\text{laser}} = {}^{\text{odom}}T_{\text{base\_link}}\; {}^{\text{base\_link}}T_{\text{laser}}

   a. Rotation: :math:`M = M_1 M_2`, a 90° and a 180° turn: 270°, the same as -90°.
   b. Position: :math:`p = M_1 p_2 + p_1` = (0.00, 0.02, 0.13) + (1.00, 1.00, 0.00) = (1.00, 1.02, 0.13) m.

#. **Frame to pose.** The frame goes back into a pose, the pose of ``laser`` in ``odom`` (the arrow marked ?):

   a. Position: :math:`p` = (1.00, 1.02, 0.13) m.
   b. Orientation: ``M.GetQuaternion(x, y, z, w)`` gives (0, 0, -0.707, 0.707), a -90° turn.

#. **Frame × vector.** A point :math:`q` on the wall ahead moves to ``odom``:

   .. math::

      {}^{\text{odom}}q = {}^{\text{odom}}T_{\text{laser}}\; {}^{\text{laser}}q = M\, {}^{\text{laser}}q + p

   For the point (-0.89, 0.00, 0.00) m in ``laser``, chosen on the wall ahead:

   a. Turn: :math:`M` (-0.89, 0.00, 0.00) = (0.00, 0.89, 0.00).
   b. Shift: (0.00, 0.89, 0.00) + (1.00, 1.02, 0.13) = (1.00, 1.91, 0.13) m in ``odom``, on the wall.

.. figure:: /_static/images/l13/kdl_frame_3d.png
   :width: 100%
   :alt: Top, four steps in a row, the second picked: Pose to frame, Frame times frame, Frame to pose, Frame times vector. Left, a box reads: odom T laser equals odom T base_link times base_link T laser. 1. Rotation: M = M1 M2, a 90° and a 180° turn: 270°, the same as -90°. 2. Position: p = M1 p2 + p1 = (0.00, 0.02, 0.13) + (1.00, 1.00, 0.00) = (1.00, 1.02, 0.13) m. Right, a 3D view of a hall with gray walls: the odom frame at the left, the small see-through ROSbot at the right with its base_link and laser frames. A violet dotted arrow tagged 1 runs from odom to base_link along the floor, a short violet arrow tagged 2 rises from base_link to laser, and a green dotted arrow tagged with a question mark runs from odom to laser.

   Frame × frame: arrows 1 and 2 are known, and the green arrow is computed from them.

The KDL point node does steps 1, 2 and 4 with the real odometry. It never needs step 3, because it publishes no pose: it only logs numbers.

Coding the KDL Point Together
"""""""""""""""""""""""""""""

Do the job of ``nearest_point_node`` with no tf2 at all: KDL frames, multiplied in the node.

.. list-table::
   :widths: 25 75

   * - Package
     - ``l13_rosbot``
   * - File
     - | ``kdl_point_node.hpp``
       | ``kdl_point_node.cpp``
       | ``kdl_point_main.cpp``
   * - Node
     - ``kdl_point_node``
   * - Executable
     - ``kdl_point_exe``

The node has three subscriptions:

- **The robot.** ``/robot_description``: the URDF, sent once.
- **The pose.** ``/odometry/filtered``: ``base_link`` in ``odom``.
- **The points.** ``/scan``: the lidar's returns.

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

- Lines 28 to 33: the URDF text becomes a KDL tree: one segment per link.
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

- Lines 40 to 43: the solver wants one angle per joint. This chain's joints are all fixed, so it has none.
- Lines 44 to 49: forward kinematics gives the frame of ``laser`` in ``base_link``.
- Line 50: the frame is stored for every scan: the URDF does not change.

Step 3: Two Frames Move the Point
"""""""""""""""""""""""""""""""""

The odometry pose becomes a frame (first block). Then two products move the point (second block):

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

- Lines 100 to 102: the nearest return, as a point in ``laser``.
- Lines 103 and 104: ``odom`` to ``base_link``, times ``base_link`` to ``laser``: ``laser`` in ``odom``.
- Line 105: that frame times the point: the point in ``odom``.

Step 4: The New Dependencies
""""""""""""""""""""""""""""

Two message packages and KDL, named in both files:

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

Run the KDL node with the robot at its start. It first prints the frame it built from the URDF:

.. code-block:: bash

   ros2 run l13_rosbot kdl_point_exe --ros-args -p use_sim_time:=true

.. code-block:: text

   base_link to laser: joints 0, position (0.020, 0.000, 0.131), yaw 3.142 rad (180.000 deg)
   nearest point: laser (-0.05, -1.91), odom (0.08, 1.91)
   nearest point: laser (0.03, -1.91), odom (-0.01, 1.91)

- **Same frame.** ``tf2_echo base_link laser`` gives (0.020, 0, 0.131), turned 180°.
- **Same wall.** ``nearest_point_node`` also puts the wall about 1.91 m along :math:`y`.
- **Noise.** Each line is a new scan: :math:`x` moves with the lidar's noise.

KDL Frames or a tf2 Listener
""""""""""""""""""""""""""""

Both multiply the same transforms. They differ in where the transforms come from, and which time they use:

.. list-table::
   :header-rows: 1
   :widths: 20 40 40

   * -
     - tf2 listener
     - KDL frames
   * - **Transforms**
     - From ``/tf`` and ``/tf_static``, kept in a buffer.
     - From messages the node reads (a URDF, an odometry pose).
   * - **Time**
     - The scan's stamp: the robot's pose when the scan was taken.
     - The latest odometry message, whatever its time.
   * - **Which frames**
     - Any two frames of the tree, by name.
     - Only the frames the node builds.

If the odometry pose were 50 ms old while the robot turns at 0.5 rad/s, it would be 0.025 rad off: about 0.05 m at 1.9 m (0.025 × 1.9). The lidar's noise, about 0.1 m, hides that error in the simulation.

When a Lookup Fails
^^^^^^^^^^^^^^^^^^^

A lookup fails in three ways: a frame is missing, the tree is in two pieces, or the time is outside the buffer. tf2 throws a different exception for each.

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

The pose arrives 20 times a second, so a question about "right now" often comes a little too early:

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

- **Wait a little.** The last argument of ``lookupTransform`` and ``transform`` is a timeout. The call waits, at most that long.
- **Keep it short.** The next scan waits too. When the time runs out, tf2 throws: our run printed "point dropped" for a few scans, then went on.

Debugging Frames
----------------

The last section caught failed lookups in code. This section looks at broken trees, and at how each one shows in the error message and in the tools of the frame tree part: ``view_frames`` and ``rqt_tf_tree`` (:ref:`Draw the Whole Tree <l13-draw-tree>`) and RViz (:ref:`See the Frames in RViz <l13-see-rviz>`).

Broken Trees
^^^^^^^^^^^^

Five mistakes, each made on purpose in the simulation. The error message often points far from the cause, so learn how each one looks.

Five Mistakes and Their Symptoms
""""""""""""""""""""""""""""""""

Each mistake, with what you see and the fix:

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

A second broadcaster gives ``base_link`` a second parent, ``map``. Then ask for ``base_link`` in ``map``:

.. code-block:: bash

   ros2 run tf2_ros static_transform_publisher \
     --x 5 --frame-id map --child-frame-id base_link

.. code-block:: bash

   ros2 run tf2_ros tf2_echo map base_link

.. code-block:: text

   At time 0.0
   - Translation: [5.000, 0.000, 0.000]
   Failure at 1795584260.107
   Exception thrown:Could not find a connection between 'map' and 'base_link'
   because they are not part of the same tree.Tf has two or more unconnected trees.

- **Once: 5 m.** The new broadcaster sends once, so the answer comes once.
- **Then cut off.** ``ekf`` sends 20 times a second: ``base_link`` is back under ``odom``.
- **The fix.** Give a new frame its own name, as ``dock`` and ``pan_link`` have.

Find Why a Lookup Fails
"""""""""""""""""""""""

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

The next lecture is **Robot Autonomy Architecture**, on Tuesday, December 8, 2026: Sense-Plan-Act, and where AI and machine learning fit. I am traveling for work that day, so I will not be on campus. I will teach this class remotely or pre-record it, and a Canvas announcement will say which.

Before then:

- Complete the L13 :doc:`exercises <l13_exercises>` and :doc:`quiz <l13_quiz>` on ReadTheDocs.
- Read `REP 105 <https://www.ros.org/reps/rep-0105.html>`_ [2]_ and `ROS 2 Jazzy: tf2 <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html>`_ [5]_.

Also: :doc:`GP2 </assignments/gp2>`, due December 11, uses this lecture in Week 2: the checkpoint frames (R7) and the camera-to-``odom`` transform (R10).

.. [1] Tully Foote and Mike Purvis. REP 103: Standard Units of Measure and Coordinate Conventions. https://www.ros.org/reps/rep-0103.html.
.. [2] Wim Meeussen. REP 105: Coordinate Frames for Mobile Platforms. https://www.ros.org/reps/rep-0105.html.
.. [3] Open Robotics. Concepts: Tf2. https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Tf2.html. ROS 2 Documentation: Jazzy.
.. [4] Orocos Project. Kinematics and Dynamics Library (KDL). https://www.orocos.org/kdl.
.. [5] Open Robotics. tf2. https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html. ROS 2 Documentation: Jazzy.
.. [6] Slamtec. RPLIDAR S2: Specifications. https://www.slamtec.com/en/s2/spec.
