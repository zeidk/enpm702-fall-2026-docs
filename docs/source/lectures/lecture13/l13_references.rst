References
==========


.. dropdown:: Lecture 13
    :class-container: sd-border-secondary
    :open:

    .. card::
        :class-card: sd-border-secondary

        **ENPM702 L13: Frames and Transforms**

        Coordinate frames and why a robot needs several: the stories of a mobile robot, an arm and a car, the frames of REP 105, the ROSbot's frames and where they come from, the frame tree and tf2, and the tools that draw the tree: ``rqt_tf_tree``, ``view_frames`` and RViz. Static broadcasters: the ``TransformStamped`` message, the dock frame, and the command-line publisher. Dynamic broadcasters: a turning mount that sends its transform 20 times a second. Listening: the buffer, ``lookupTransform``, the time to ask for, how a lidar sees and the ``LaserScan`` message, moving a point from ``laser`` to ``odom``, KDL frames, and the three tf2 exceptions. Debugging: five broken trees and how each one shows.

        **Before the lecture**: update your copy of the course repository and build ``l13_rosbot``.

        **Before next class**: complete the L13 exercises and quiz, and read REP 105 and the ROS 2 Jazzy tf2 pages below.


.. dropdown:: Required Reading
    :class-container: sd-border-secondary
    :open:

    - Wim Meeussen. `REP 105: Coordinate Frames for Mobile Platforms <https://www.ros.org/reps/rep-0105.html>`_.
    - Open Robotics. `tf2 <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html>`_. ROS 2 Documentation: Jazzy.


.. dropdown:: Sources Cited in the Lecture
    :class-container: sd-border-secondary

    **ROS 2 Documentation: Jazzy** (Open Robotics)

    - `tf2 <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html>`_
    - `Concepts: Tf2 <https://docs.ros.org/en/jazzy/Concepts/Intermediate/About-Tf2.html>`_

    **ROS Enhancement Proposals**

    - Wim Meeussen. `REP 105: Coordinate Frames for Mobile Platforms <https://www.ros.org/reps/rep-0105.html>`_
    - Tully Foote and Mike Purvis. `REP 103: Standard Units of Measure and Coordinate Conventions <https://www.ros.org/reps/rep-0103.html>`_

    **Libraries**

    - Orocos Project. `Kinematics and Dynamics Library (KDL) <https://www.orocos.org/kdl>`_

    **Sensors**

    - Slamtec. `RPLIDAR S2: Specifications <https://www.slamtec.com/en/s2/spec>`_


.. dropdown:: Further Reading
    :class-container: sd-border-secondary

    Further reading after class, grouped by topic.

    - **Frames and the tree:** `REP 103 <https://www.ros.org/reps/rep-0103.html>`_ (units and axes) and `REP 105 <https://www.ros.org/reps/rep-0105.html>`_ (frame names).
    - **tf2:** `Introducing tf2 <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Introduction-To-Tf2.html>`_. Writing a `static broadcaster <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Writing-A-Tf2-Static-Broadcaster-Cpp.html>`_, a `broadcaster <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Writing-A-Tf2-Broadcaster-Cpp.html>`_ and a `listener <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Writing-A-Tf2-Listener-Cpp.html>`_ in C++.
    - **Mobile robots:** the :doc:`Mobile Robot Messages </reading_material/robot_messages/rmsg_index>` reading (the quaternion and the yaw formula).
    - **The ROSbot:** :doc:`ROSbot Simulation </setup/rosbot_simulation>` (the simulation's frames and topics).


.. dropdown:: Image Credits
    :class-container: sd-border-secondary

    The pictures in the interactive slides, which the figures of the lecture page show:

    - **3D models**, Sketchfab, `CC BY 4.0 <https://creativecommons.org/licenses/by/4.0/>`_:

      - `"Black Honey - Robotic Arm" <https://sketchfab.com/3d-models/black-honey-robotic-arm-c50671f2a8e74de2a2e687103fdc93ab>`_ by `re1monsen <https://sketchfab.com/re1monsen>`_ (modified: colors from its texture, a part of its motion).
      - `"VEHICLE - TESLA MODEL 3" <https://sketchfab.com/3d-models/vehicle-tesla-model-3-43512c27667f412297bced6b9857a735>`_ by `Thcyrax <https://sketchfab.com/thcyrax>`_ (modified: body and wheels only, painted white).

    - **The ROSbot's 3D model**, from Husarion's `rosbot_description <https://github.com/husarion/rosbot_ros>`_, `Apache License 2.0 <https://www.apache.org/licenses/LICENSE-2.0>`_.
    - **Box icons**, `Font Awesome Free 6.7.2 <https://fontawesome.com>`_, `CC BY 4.0 <https://creativecommons.org/licenses/by/4.0/>`_.
