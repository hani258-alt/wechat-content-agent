import json

from backend.core.llm_client import LLMClient


def test_parse_json_response_ignores_text_before_json():
    content = """
说明：下面是JSON，字段含义可参考 {title: string}。

```json
{
  "topics": [
    {
      "title": "春季婚戒选题",
      "reason": "适合婚季推广"
    }
  ]
}
```
"""

    result = LLMClient._parse_json_response(None, content)

    assert result["topics"][0]["title"] == "春季婚戒选题"


def test_parse_json_response_accepts_uppercase_json_fence():
    content = """```JSON
{"review_result": "通过", "quality_score": 8}
```"""

    result = LLMClient._parse_json_response(None, content)

    assert result == {"review_result": "通过", "quality_score": 8}


def test_parse_json_response_raises_json_decode_error_when_missing_object():
    try:
        LLMClient._parse_json_response(None, "没有JSON对象")
    except json.JSONDecodeError:
        return

    raise AssertionError("Expected JSONDecodeError")
