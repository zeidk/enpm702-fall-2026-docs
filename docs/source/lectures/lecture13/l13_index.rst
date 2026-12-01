====================================================
L13: Frames and Transforms
====================================================

Overview
--------

Every position and orientation is measured in a **coordinate frame**. This lecture shows why a mobile robot, an arm and a car each need several frames, and how ROS 2 keeps them in one place. The frames of a robot form a **frame tree**: each frame has one parent, and a **transform** says where a frame is in its parent. The standard names of **REP 105** (``map``, ``odom`` and ``base_link``) and the ROSbot's own frames, which come from its URDF, are the examples. **tf2** is the library that keeps the tree. Each node that needs transforms keeps its own **buffer**, filled from two topics: ``/tf`` and ``/tf_static``.

The lecture then writes code for the tree. A **static broadcaster** sends the frame of a charging dock once, and a **dynamic broadcaster** sends the frame of a turning mount 20 times a second. A **listener** looks up where one frame is in another and moves a lidar point from ``laser`` to ``odom``. The lecture notes also show how a node can multiply the frames itself with **KDL**; the slides give it one slide. The last section shows five broken trees, and how each one looks in the error message and in the tools that draw the running tree: ``view_frames``, ``rqt_tf_tree``, ``tf2_echo`` and RViz. The frame tree part introduces those tools.

The frames of the ROSbot (``odom``, ``base_link`` and the sensor frames) are the ones of :doc:`ROSbot Simulation </setup/rosbot_simulation>`. :doc:`Mobile Robot Messages </reading_material/robot_messages/rmsg_index>` explains the quaternion and the yaw of a robot on a floor.

Before the lecture, do the three steps of the Before Class part of the :doc:`l13_lecture`: update your copy of the course repository, start the simulation once, and build the package ``l13_rosbot``.

.. admonition:: Learning Objectives
   :class: learning-objectives

   By the end of this lecture, you will be able to:

   - Explain what a **coordinate frame** is, and why a robot needs several: one for each sensor, one for its body and one for the world.
   - Name the frames of **REP 105**, and say which frame is the parent of which.
   - Describe the **frame tree** and a **transform**, and say what **tf2** keeps and where each node gets its copy of the tree.
   - Tell a **static** transform from a **dynamic** one, and name the topic each uses.
   - Read a ``TransformStamped`` message: the parent, the child, the translation and the rotation.
   - Write a **static broadcaster** and a **dynamic broadcaster** in C++, and check them with ``tf2_echo``.
   - Write a **listener**: a buffer, a listener and a ``lookupTransform`` call with a target, a source and a time, and choose the time to ask for.
   - Move a point from one frame to another with tf2, and say what happens when its header names the wrong frame.
   - Multiply **KDL frames** in a node, and say how that differs from a tf2 listener.
   - Name the three tf2 exceptions and their causes, and find a broken tree with ``view_frames``, ``rqt_tf_tree``, ``tf2_echo`` and RViz.

Interactive Slides
------------------

The slides from class as a web page you can try: pick a frame to see its object's numbers, move a point and a robot with sliders, click frames of the tree, play the motions, and step through the measured runs. It runs in your browser, with nothing to install. The :doc:`l13_interactive` page says how to use it.

.. button-link:: interactive/L13_interactive.html
   :color: primary
   :shadow:

   Open the interactive slides

.. toctree::
   :hidden:
   :maxdepth: 2
   :titlesonly:

   l13_lecture
   l13_interactive
   l13_exercises
   l13_quiz
   l13_references

Next Steps
----------

- In the next lecture (:doc:`L14: Robot Autonomy Architecture <../lecture14/l14_index>`, Tuesday, December 8, 2026), we will cover Sense-Plan-Act, and where AI and machine learning fit. I am traveling for work that day, so I will not be on campus. I will teach this class remotely or pre-record it, and a Canvas announcement will say which.
- Before next class: complete the L13 exercises and quiz, and read `REP 105 <https://www.ros.org/reps/rep-0105.html>`_ and `ROS 2 Jazzy: tf2 <https://docs.ros.org/en/jazzy/Tutorials/Intermediate/Tf2/Tf2-Main.html>`_.
- The :doc:`GP2 instructions </assignments/gp2>`, due December 11, use this lecture in Week 2: the checkpoint frames (R7) and the camera-to-``odom`` transform (R10).
