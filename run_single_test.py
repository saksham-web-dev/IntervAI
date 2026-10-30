import sys
import os
sys.path.insert(0, 'C:/saksham2/IntervAI')
os.chdir('C:/saksham2/IntervAI')

import pytest
import sys
sys.exit(pytest.main(['tests/test_auth.py::TestAuthentication::test_login_success', '-v', '-s']))