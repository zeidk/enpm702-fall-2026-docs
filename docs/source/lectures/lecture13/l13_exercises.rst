====================================================
ROS Exercises
====================================================

These exercises use the package ``l13_rosbot`` of the lecture, in your own workspace, with the Gazebo simulation running (``ros2 launch gp2_bringup gp2_sim.launch.py``). Restart the simulation before each run, so the robot starts at the origin and faces east. Start each node with ``use_sim_time`` set to true, as the lecture does.

.. note::

   Build and run from the workspace's top folder:

   .. code-block:: bash

      cd ~/ros2_ws
      colcon build --packages-select l13_rosbot
      source install/setup.bash

----


.. dropdown:: Exercise 1: A Frame Under the Dock
    :icon: rocket
    :class-container: sd-border-primary
    :class-title: sd-font-weight-bold

    **Goal**

    Add a frame to the tree with the command-line publisher, and predict its numbers by moving it through the dock's frame.

    **Specification**

    1. The dock is at (2, -2) m in ``odom``, and its :math:`x` axis points north (a yaw of 90°). A robot that wants to dock waits 1 m in front of the dock, along the dock's :math:`x` axis. Before you run anything, work out where that waiting point is in ``odom``, and what the yaw of a frame placed there, with no turn of its own relative to the dock, is in ``odom``.
    2. Start ``dock_frame_exe``. In a second terminal, publish a frame ``approach`` under ``dock`` with ``static_transform_publisher``: 1 m along the dock's :math:`x` axis and no rotation. Choose the options yourself: the parent is ``--frame-id`` and the child ``--child-frame-id``.
    3. Check your prediction with ``ros2 run tf2_ros tf2_echo odom approach``. Compare the translation and the yaw.
    4. Ask for the same frame from the robot: ``ros2 run tf2_ros tf2_echo base_link approach``. The robot is at its start, facing east. Say why the translation of this answer is the one you found in step 1.
    5. Run ``ros2 run tf2_tools view_frames``. The simulation alone has 25 arrows. How many do you expect now, and how many does the PDF show? Which arrow is the new one, and is it static or dynamic?


.. dropdown:: Exercise 2: Distance to the Dock
    :icon: rocket
    :class-container: sd-border-primary
    :class-title: sd-font-weight-bold

    **Goal**

    Change ``dock_listener_node`` so that it also logs how far away the dock is.

    **Specification**

    1. In ``look_up_dock``, after a successful lookup, compute the distance :math:`\sqrt{x^2 + y^2}` from the translation of the transform, and log it with two decimals, for example ``distance 2.83 m``. Keep the code that handles the exception.
    2. Before you run it, compute the distance that the node should log while the robot is at its start, with the dock at (2, -2) m in ``base_link``.
    3. Start the simulation, ``dock_frame_exe`` and your listener. Compare the first distance with your prediction.
    4. Drive the robot with a ``TwistStamped`` command on ``/cmd_vel``, then stop it. Read the translation of the dock in ``base_link`` and the distance from the log. Then read the pose of ``base_link`` in ``odom`` with ``ros2 topic echo --once --no-arr /odometry/filtered``, and compute the distance from the robot to the dock (2, -2) in ``odom``. The two distances should agree. Say why a distance does not depend on the frame it is measured in, while the :math:`x` and :math:`y` of the translation do.
    5. Check the case of a missing frame: start your listener with no dock node. Read the warning and say which exception it comes from. The node must keep running.


.. dropdown:: Exercise 3: Your Own Turning Mount
    :icon: rocket
    :class-container: sd-border-warning
    :class-title: sd-font-weight-bold

    **Goal**

    Change the motion of ``pan_frame_node`` and predict, from the formula of the lecture, the yaw that ``tf2_echo`` prints.

    **Specification**

    1. Set the amplitude to 30° and the period to 4 s with the node's parameters. Start the node as ``ros2 run l13_rosbot pan_frame_exe --ros-args -p use_sim_time:=true -p amplitude_deg:=30.0 -p period_s:=4.0``. No rebuild is needed.
    2. The yaw of ``pan_link`` in ``base_link`` is :math:`A \sin\frac{2\pi t}{T}`, where :math:`t` is the time of the transform. Before you run anything, work out the yaw at :math:`t` = 1.0 s, at :math:`t` = 2.0 s and at :math:`t` = 10.5 s.
    3. With the node running, run ``ros2 run tf2_ros tf2_echo base_link pan_link``. Read the time that ``tf2_echo`` prints with each answer, and compute the yaw that your formula gives for that time. Compare it with the yaw in degrees that ``tf2_echo`` prints. They should agree to within 0.1°.
    4. While the node runs, count the messages on ``/tf`` with ``ros2 topic hz /tf``. The node still sends 20 transforms a second. Does the total rate change when you change the period? Say why.
    5. Stop the node while ``tf2_echo`` runs. What does ``tf2_echo`` print, and how can you tell that the broadcaster has stopped?
