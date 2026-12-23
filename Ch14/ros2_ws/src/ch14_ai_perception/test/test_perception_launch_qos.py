"""Verify that the reader launch exposes the detector's existing replay QoS."""
from importlib.util import spec_from_file_location,module_from_spec
from pathlib import Path
import unittest
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch import LaunchContext
from launch.utilities import perform_substitutions

class ReaderLaunch(unittest.TestCase):
    def test_qos_and_trace_explicit_and_default(self):
        path=Path(__file__).resolve().parents[1]/'launch/perception.launch.py'
        spec=spec_from_file_location('reader_perception_launch',path)
        m=module_from_spec(spec);spec.loader.exec_module(m)
        entities=m.generate_launch_description().entities
        declarations={e.name:e for e in entities if isinstance(e,DeclareLaunchArgument)}
        for k,v in {'sensor_reliability':'best_effort','trace_inputs':'false'}.items():
            self.assertIn(k,declarations)
            self.assertEqual(perform_substitutions(LaunchContext(),declarations[k].default_value),v)
        self.assertEqual(sum(isinstance(e,Node) for e in entities),1)
if __name__=='__main__':unittest.main()
