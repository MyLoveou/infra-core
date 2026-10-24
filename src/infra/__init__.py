"""infra —— 面向下游项目的基础设施服务。

提供 cookie / token / 设备 / IP 四类资源池与各平台 API 适配。
"""

from pkgutil import extend_path

__path__ = extend_path(__path__, __name__)
__version__ = "0.2.0"
