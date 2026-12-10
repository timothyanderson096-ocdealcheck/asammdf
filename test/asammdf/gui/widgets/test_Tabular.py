from datetime import UTC, datetime
from unittest import TestCase

import numpy as np
import pandas as pd
from PySide6 import QtWidgets

from asammdf.gui.widgets.tabular import Tabular


class TestTabularChannelAlignment(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])

    def test_incremental_channels_align_by_timestamp(self):
        frames = (
            pd.DataFrame({"channel1": [0, 1, 2, 3]}, index=[0.0, 1.0, 2.0, 3.0]),
            pd.DataFrame({"channel2": [1, 2, 3]}, index=[0.0, 1.0, 2.0]),
            pd.DataFrame({"channel3": [4, 5]}, index=[2.0, 3.0]),
        )
        for order in ((0, 1, 2), (2, 1, 0)):
            with self.subTest(order=order):
                table = Tabular(frames[order[0]].copy(), start=datetime(2025, 1, 1, tzinfo=UTC))
                self.addCleanup(table.close)
                for index in order[1:]:
                    table.add_new_channels(frames[index].copy())
                actual = table.tree.pgdf.df
                np.testing.assert_array_equal(actual["timestamps"], [0, 1, 2, 3])
                np.testing.assert_equal(actual["channel1"].to_numpy(), [0, 1, 2, 3])
                np.testing.assert_equal(actual["channel2"].to_numpy(), [1, 2, 3, np.nan])
                np.testing.assert_equal(actual["channel3"].to_numpy(), [np.nan, np.nan, 4, 5])
