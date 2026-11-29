====================================================
Quiz
====================================================

This quiz covers the key concepts from Lecture 13: Frames and Transforms. Topics include coordinate frames and the frame tree (REP 105 and the ROSbot's frames), ``/tf`` and ``/tf_static``, the ``TransformStamped`` message, static and dynamic broadcasters, listening (the buffer, ``lookupTransform`` and the time to ask for), moving a point from one frame to another, KDL frames, the three tf2 exceptions, and debugging with ``view_frames``, ``tf2_echo`` and RViz.

.. note::

   **Instructions:**

   - Multiple choice questions have exactly one correct answer.
   - Click the dropdown after each question to reveal the answer.


----


Multiple Choice (Questions 1-14)
====================================================

.. admonition:: Question 1
   :class: hint

   Which topic carries the **static** transforms of the ROSbot's tree?

   A. ``/tf``

   B. ``/tf_static``

   C. ``/transforms``

   D. ``/odometry/filtered``

.. dropdown:: Answer
   :class-container: sd-border-success

   **B**, ``/tf_static``

   Static transforms are sent once on ``/tf_static``, and a node that starts later still gets the last message (durability transient local). Transforms that change, such as ``odom`` to ``base_link``, are sent again and again on ``/tf``, and a late listener gets only new messages (durability volatile). ``/odometry/filtered`` is a topic of odometry messages, not a transform topic.


.. admonition:: Question 2
   :class: hint

   In a ``TransformStamped`` message, which field names the **parent** frame?

   A. ``child_frame_id``

   B. ``transform.translation``

   C. ``header.frame_id``

   D. ``header.stamp``

.. dropdown:: Answer
   :class-container: sd-border-success

   **C**, ``header.frame_id``

   ``header.frame_id`` is the parent: the frame the numbers are measured in. ``child_frame_id`` is the child, the frame the message describes. The translation and the rotation say where the child is in the parent.


.. admonition:: Question 3
   :class: hint

   What does ``ros2 run tf2_ros tf2_echo base_link laser`` print?

   A. Where ``base_link`` is in ``laser``

   B. The distance between the two frames

   C. The rate of the transform in hertz

   D. Where ``laser`` is in ``base_link``

.. dropdown:: Answer
   :class-container: sd-border-success

   **D**

   The first name is the target frame and the second is the source. tf2 prints where the source is in the target. In the lecture, the answer is a translation of (0.020, 0.000, 0.131) m: the lidar is 0.020 m ahead of ``base_link`` and 0.131 m above it.


.. admonition:: Question 4
   :class: hint

   In REP 105, which frame is the parent of ``odom``, and which frame is its child?

   A. ``base_link`` is the parent and ``map`` is the child.

   B. ``map`` is the parent and ``base_link`` is the child.

   C. ``earth`` is the parent and ``base_link`` is the child.

   D. ``odom`` has no parent and no child.

.. dropdown:: Answer
   :class-container: sd-border-success

   **B**

   REP 105 says: "The ``map`` frame is the parent of ``odom``, and ``odom`` is the parent of ``base_link``". The chain is ``earth``, ``map``, ``odom``, ``base_link``. In the course simulation, nothing publishes ``earth`` or ``map``, so ``odom`` is the root of the tree.


.. admonition:: Question 5
   :class: hint

   The lidar's point is at (-1.82, -0.58) m in ``laser``. The transform of ``laser`` in ``base_link`` is a translation of (0.020, 0, 0.131) m and a turn of 180° about :math:`z`. What is the point's :math:`x` in ``base_link``?

   A. -1.80 m

   B. -1.84 m

   C. 1.80 m

   D. 1.84 m

.. dropdown:: Answer
   :class-container: sd-border-success

   **D**, 1.84 m

   Turning by 180° about :math:`z` changes the sign of :math:`x` and :math:`y`: (1.82, 0.58). Adding the translation gives :math:`x` = 1.82 + 0.020 = 1.84 m and :math:`y` = 0.58 m. The lecture gives (1.84, 0.58, 0.13) m. A point ahead of the robot has a negative :math:`x` in ``laser``, because the lidar's :math:`x` axis points backward.


.. admonition:: Question 6
   :class: hint

   ``dock_frame_node`` publishes ``dock`` in ``odom`` at (2, -2) m with a yaw of 90°. What quaternion does ``tf2_echo odom dock`` print?

   A. (0, 0, 0.707, 0.707)

   B. (0, 0, 0, 1)

   C. (0.707, 0.707, 0, 0)

   D. (0, 0, 1, 0)

.. dropdown:: Answer
   :class-container: sd-border-success

   **A**, (0, 0, 0.707, 0.707)

   A turn by 90° about :math:`z` has :math:`z = \sin 45° = 0.707` and :math:`w = \cos 45° = 0.707`. (0, 0, 0, 1) is no turn, and (0, 0, 1, 0) is a turn by 180°, the one of the lidar.


.. admonition:: Question 7
   :class: hint

   ``pan_frame_node`` of the lecture turns ``pan_link`` by :math:`A \sin\frac{2\pi t}{T}` with :math:`A = 60°` and :math:`T = 8` s. What is the yaw at :math:`t = 2` s?

   A. 0°

   B. 30°

   C. 42.4°

   D. 60°

.. dropdown:: Answer
   :class-container: sd-border-success

   **D**, 60°

   :math:`2\pi \times 2 / 8 = \pi/2`, and :math:`\sin(\pi/2) = 1`, so the yaw is 60° × 1 = 60°. The quaternion is (0, 0, 0.500, 0.866). 0° is the yaw at :math:`t = 0` and at :math:`t = 4` s.


.. admonition:: Question 8
   :class: hint

   Which broadcaster does each frame need? ``odom`` to ``dock`` (a dock fixed to the floor), and ``base_link`` to ``pan_link`` (a mount that turns).

   A. Both use ``StaticTransformBroadcaster``.

   B. The dock uses ``TransformBroadcaster``, the mount ``StaticTransformBroadcaster``.

   C. Both use ``TransformBroadcaster``.

   D. The dock uses ``StaticTransformBroadcaster``, the mount ``TransformBroadcaster``.

.. dropdown:: Answer
   :class-container: sd-border-success

   **D**

   Ask one question: can the child move in its parent? The dock never moves in ``odom``, so it uses a static broadcaster that sends once, on ``/tf_static``. The mount turns, so it uses a ``TransformBroadcaster`` that sends again and again (here every 50 ms) on ``/tf``.


.. admonition:: Question 9
   :class: hint

   A listener starts after ``dock_frame_exe`` has been stopped. What does it find?

   A. The dock, because ``/tf_static`` keeps the last message.

   B. The dock, for 10 s, because the buffer keeps 10 s.

   C. Nothing: it warns that ``dock`` does not exist, again and again.

   D. Nothing, and the node crashes.

.. dropdown:: Answer
   :class-container: sd-border-success

   **C**

   When the node stops, its last message goes with it, so a listener that starts later has no dock. The listener of the lecture catches the exception and warns every second, so the node keeps running. If the dock node is still running when the listener starts, ``/tf_static`` gives the listener the last message.


.. admonition:: Question 10
   :class: hint

   By default, how long does the tf2 buffer keep transforms, and what happens when you ask for a time 12 s before the newest one?

   A. It keeps 10 s. tf2 throws an ``ExtrapolationException``.

   B. It keeps 10 s. tf2 interpolates from the oldest transform.

   C. It keeps 60 s. tf2 returns the transform.

   D. It keeps 10 s. tf2 throws a ``LookupException``.

.. dropdown:: Answer
   :class-container: sd-border-success

   **A**

   The buffer keeps 10 s by default. A time before the oldest transform is an extrapolation into the past, and tf2 refuses: it does not guess. Between two received transforms, tf2 interpolates. A ``LookupException`` is for a frame that does not exist.


.. admonition:: Question 11
   :class: hint

   Both ``odom`` and ``lost`` exist, but no chain of parents joins them. Which exception does ``lookupTransform`` throw?

   A. ``LookupException``

   B. ``ConnectivityException``

   C. ``ExtrapolationException``

   D. ``InvalidArgumentException``

.. dropdown:: Answer
   :class-container: sd-border-success

   **B**

   "Could not find a connection between 'odom' and 'lost' because they are not part of the same tree". ``LookupException`` means that a frame does not exist, and ``ExtrapolationException`` means that the time is outside the buffer. All of them are a ``tf2::TransformException``, so one ``catch`` gets them all.


.. admonition:: Question 12
   :class: hint

   ``pan_frame_exe`` is stopped while ``tf2_echo base_link pan_link`` runs. What do you see?

   A. An error message that names ``pan_link``.

   B. The terminal closes.

   C. The last transform with the same time, again and again, and no warning.

   D. The yaw keeps changing, because tf2 predicts the motion.

.. dropdown:: Answer
   :class-container: sd-border-success

   **C**

   ``tf2_echo`` prints the last transform with the same time (231.852 s in the lecture), and nothing warns you. Check the **time** that a lookup returns: a transform that stopped changing can look right.


.. admonition:: Question 13
   :class: hint

   A node of a simulation runs without ``use_sim_time``. Its transforms reach the tree stamped with 1795584125 s, and a lookup at 125 s fails. Which message tells you which node to fix?

   A. The error names the frame, ``pan_link``, from the broadcaster that ran without ``use_sim_time``.

   B. The error names the topic ``/clock``.

   C. The error names the package ``tf2_ros``.

   D. The error does not name anything.

.. dropdown:: Answer
   :class-container: sd-border-success

   **A**

   "Lookup would require extrapolation into the past. Requested time 125.048000 but the earliest data is at time 1795584125.858243, when looking up transform from frame [pan_link]". The wrong node's data starts 1.8 billion seconds later: 1795584125 s is a date, 25 November 2026, because the node used the computer's clock. Set ``use_sim_time`` for every node of one simulation.


.. admonition:: Question 14
   :class: hint

   ``nearest_point_node`` moves the point to ``odom`` with ``buffer_.transform(in_laser, "odom", tf2::durationFromSec(0.1))``. What does the last argument do?

   A. It makes the call wait at most 0.1 s for the transform of the scan's time.

   B. It asks for the transform from 0.1 s ago.

   C. It sets the buffer's length to 0.1 s.

   D. It makes tf2 interpolate over 0.1 s.

.. dropdown:: Answer
   :class-container: sd-border-success

   **A**

   The last argument is a timeout. The pose arrives 20 times a second, so the transform of the scan's time may not be there yet. The call waits inside the callback, at most 0.1 s. When the time runs out, tf2 throws, and the node drops the point. Keep the timeout short, because the next scan waits too.



----


True / False (Questions 15-20)
====================================================

.. admonition:: Question 15
   :class: hint

   **True or False:** A frame can have two parents, as long as both parents publish a transform for it.

.. dropdown:: Answer
   :class-container: sd-border-success

   **False.**

   "Each frame can only have one parent" (REP 105). When a second broadcaster gives ``base_link`` the parent ``map``, the last sender decides. The ``ekf`` sends 20 times a second, so ``base_link`` goes back under ``odom``, and ``map`` is cut off. Give a new frame its own name, under an existing one.


.. admonition:: Question 16
   :class: hint

   **True or False:** tf2 is a node that keeps one copy of the frame tree for all the nodes of a robot.

.. dropdown:: Answer
   :class-container: sd-border-success

   **False.**

   tf2 is a library, not a node. There is no tree stored in one place. Nodes publish transforms on ``/tf`` and ``/tf_static``, and each node that needs transforms keeps its own tf2 buffer, filled from those two topics.


.. admonition:: Question 17
   :class: hint

   **True or False:** ``lookupTransform("dock", "base_link", ...)`` gives the inverse of the transform that ``lookupTransform("base_link", "dock", ...)`` gives.

.. dropdown:: Answer
   :class-container: sd-border-success

   **True.**

   ``lookupTransform(target, source, time)`` says where the source is in the target. Swapping the two gives the inverse transform. In the lecture's example, the dock is at (-1.89, -0.74) m in ``base_link``, and ``base_link`` is at (2.00, 0.32) m in the dock, with the yaw 12.3° turned to -12.3°.


.. admonition:: Question 18
   :class: hint

   **True or False:** If the header of a ``PointStamped`` names the wrong frame, tf2 throws an exception.

.. dropdown:: Answer
   :class-container: sd-border-success

   **False.**

   If the frame exists, tf2 moves the point from the wrong place, with no error. In the lecture, the scan point that really belongs to ``laser`` is moved to ``odom`` as if it were in ``base_link``, and it lands in the empty hall instead of on the wall at y = 1.95 m. Check the result against something you know, such as the wall's place.


.. admonition:: Question 19
   :class: hint

   **True or False:** A node that multiplies KDL frames needs a tf2 listener to get its transforms.

.. dropdown:: Answer
   :class-container: sd-border-success

   **False.**

   The KDL node of the lecture gets ``base_link`` to ``laser`` from the robot's URDF (the ``/robot_description`` topic), and ``odom`` to ``base_link`` from ``/odometry/filtered``. It uses no tf2. The cost is the time: it uses the latest odometry message, whatever its time, where a tf2 listener uses the scan's stamp.


.. admonition:: Question 20
   :class: hint

   **True or False:** For a lidar scan of a moving robot, the transform of the scan's own ``header.stamp`` is a better time to ask for than the latest transform.

.. dropdown:: Answer
   :class-container: sd-border-success

   **True.**

   A sensor's data belongs to its own time, so the stamp gives the robot's pose when the data was taken. The cost is that the transform of that time may not be there yet: wait, or drop the data. ``tf2::TimePointZero`` is the latest time, which suits the current place of a frame, such as the dock.
