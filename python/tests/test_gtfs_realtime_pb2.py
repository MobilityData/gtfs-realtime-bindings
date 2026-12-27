#!/usr/bin/python
#
# Copyright 2015-2019 Google Inc., MobilityData
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


import os.path
from google.transit import gtfs_realtime_pb2
import unittest

class GtfsRealtimeTest(unittest.TestCase):

  def readEntity(self, filename):
    feed = gtfs_realtime_pb2.FeedMessage()
    data_dir = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(data_dir, filename), 'rb') as f:
      feed.ParseFromString(f.read())
    self.assertEqual(1, len(feed.entity))
    return feed.entity[0]

  def testParseFromString(self):
    entity = self.readEntity('vehicle_position.pb')
    self.assertEqual('1', entity.id)
    self.assertTrue(entity.HasField('vehicle'))

  def testParseTripUpdate(self):
    entity = self.readEntity('trip_update.pb')
    self.assertTrue(entity.HasField('trip_update'))
    update = entity.trip_update
    self.assertEqual('T1', update.trip.trip_id)
    self.assertEqual(1, len(update.stop_time_update))
    stop = update.stop_time_update[0]
    self.assertEqual('S2', stop.stop_id)
    self.assertEqual(-30, stop.arrival.delay)
    # An explicit on-time departure is different from an unknown delay.
    self.assertTrue(stop.departure.HasField('delay'))
    self.assertEqual(0, stop.departure.delay)

  def testParseAlert(self):
    entity = self.readEntity('alert.pb')
    self.assertTrue(entity.HasField('alert'))
    alert = entity.alert
    self.assertEqual(1700000000, alert.impact_period[0].start)
    self.assertEqual('S2', alert.informed_entity[0].stop_id)
    self.assertEqual(gtfs_realtime_pb2.Alert.ACCESSIBILITY_ISSUE, alert.effect)
    self.assertEqual(
        [('en', 'Elevator out of service'), ('es', 'Elevador fuera de servicio')],
        [(t.language, t.text) for t in alert.header_text.translation])
