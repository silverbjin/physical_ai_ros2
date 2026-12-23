# License and attribution scope / 라이선스 및 출처 고지

Owner attestation 2026-12-13: independently authored source in the reviewed packages, exact Ch08 PPO, six Ch13 RGB-D fixtures and one MoveIt JSON, exact G07 archive, and separate software/model publication under the publishing contract. This is owner attestation, not an independent legal opinion. No third-party rights are enlarged.

## Source scopes

BSD-3-Clause applies to the independently authored software covered by the owner decision, not to third-party assets or the publisher's book. Existing Apache-2.0, MIT and BSD declarations and headers remain applicable. ROS-generated test templates carrying Open Source Robotics Foundation copyright remain Apache-2.0; their headers and Apache license are preserved. Ch09/10/11 existing setup.py Apache-2.0 declarations are retained and matched in package.xml.

| Package | Declared license(s) |
|---|---|
| Ch01/robot_ws/src/my_robot_controller | BSD-3-Clause, Apache-2.0 |
| Ch01/robot_ws/src/robot_monitor | BSD-3-Clause, Apache-2.0 |
| Ch02/ros2_ws/src/my_robot_interfaces | BSD-3-Clause |
| Ch02/ros2_ws/src/my_robot_system | BSD-3-Clause, Apache-2.0 |
| Ch03/ros2_ws/src/my_robot_description | BSD-3-Clause, Apache-2.0 |
| Ch04/ros2_ws/src/my_robot_tf | BSD-3-Clause, Apache-2.0 |
| Ch06/ros2_ws/src/my_robot_control | BSD-3-Clause, Apache-2.0 |
| Ch06/ros2_ws/src/my_robot_description | BSD-3-Clause, Apache-2.0 |
| Ch07/ros2_ws/src/vision_basics | BSD-3-Clause, Apache-2.0 |
| Ch08/ros2_ws/src/my_robot_description | BSD-3-Clause, Apache-2.0 |
| Ch09/ros2_ws/src/my_quadruped_bot | Apache-2.0 |
| Ch10/ros2_ws/src/my_quadruped_bot | Apache-2.0 |
| Ch10/ros2_ws/src/my_robot_interfaces | BSD-3-Clause |
| Ch11/ros2_ws/src/my_quadruped_bot | Apache-2.0 |
| Ch11/ros2_ws/src/my_robot_interfaces | BSD-3-Clause |
| Ch14/ros2_ws/src/ch14_ai_common | AGPL-3.0-only |
| Ch14/ros2_ws/src/ch14_ai_interfaces | BSD-3-Clause |
| Ch14/ros2_ws/src/ch14_ai_perception | AGPL-3.0-only, Apache-2.0 |
| Ch14/ros2_ws/src/ch14_performance_monitor | BSD-3-Clause |
| Ch14/ros2_ws/src/ch14_rl_deployment | BSD-3-Clause, Apache-2.0 |
| Ch14/ros2_ws/src/ch14_simulation | BSD-3-Clause |

## Third-party / combined source

- ROS 2 examples: original Apache-2.0 LICENSE in Ch01/robot_ws/src/examples. Ch01 official examples may be acquired directly.
- Ch13: retain Ch13/LICENSE, existing integrated_robot_controller LICENSE and LICENSE.realtime_tools, qpmad LICENSE/NOTICE, upstream manifest and original headers; official locked 94 assets directly acquired rather than republished.
- Ch14: ch14_ai_common and the owner-controlled perception integration are offered under AGPL-3.0-only for applicable combined/derivative distribution; retain Ch13 Apache-2.0 geometry/contracts and LICENSE.ch13. Ch14/scripts/g00_cpu_smoke.py and g01_two_image_diagnostic.py are included in the AGPL scope for direct Ultralytics integration. Provide complete corresponding source for covered work, including build/install scripts and manifests, retain original notices and applicable upstream license conditions; source availability obligations apply also to applicable network use. No paid license; do not copy upstream PT or COCO images/scene textures. Direct download and local export do not waive AGPL. Ultralytics terms: https://www.ultralytics.com/license .
- Ch14/vendor/ch11_g08, vendor/ch12 and G08 derived code: exact source manifests and existing original terms retained; Ch11 package Apache-2.0 and Ch12 ROS package Apache-2.0 retained; independently authored portions under owner policy only. Historical manifest pending labels are evidence snapshots, not a grant of third-party rights. No change to vendor blobs or historical manifest hashes.
- COCO annotation CC BY 4.0 is separate from individual image rights; use fixture lock and upstream image attribution. Gazebo scene/texture terms are per source and member; acquire directly. Do not redistribute unknown-rights external files.
- Ch08 PPO, Ch13 fixtures and G07: author confirms distribution rights for exact artifacts; no new model license inferred. Use for book exercises, preserve any included third-party notices. G07 publish only after separate release authorization, exact archive hash and anonymous retrieval verification. No actual publication here.

License texts: LICENSES/BSD-3-Clause.txt, LICENSES/Apache-2.0.txt, LICENSES/AGPL-3.0-only.txt (SPDX license-list-data blob 0c97efd25b5974b974ed9a8a18207bc4f55bb338).
