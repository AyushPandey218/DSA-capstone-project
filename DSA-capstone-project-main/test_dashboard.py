import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_dashboard_controls(self):
        app = AppTest.from_file(str(Path(__file__).with_name('app.py'))).run(timeout=60)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, '21.0 km')
        self.assertTrue(any('Depot → A → C → E → G' == item.value for item in app.markdown))
        app.checkbox[0].check().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, '33.0 km')
        app.multiselect[0].set_value([]).run()
        self.assertFalse(app.exception)
        self.assertTrue(app.warning)


if __name__ == '__main__':
    unittest.main()
