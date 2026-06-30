"""
工作流可视化组件
提供工作流图形化展示功能
"""

from typing import Dict, Any, List, Optional
import json
from datetime import datetime


class WorkflowVisualizer:
    """
    工作流可视化器
    提供工作流的图形化展示功能
    """
    
    # 节点配置
    NODES = {
        "topic_agent": {
            "name": "🎯 选题生成",
            "description": "根据珠宝电商运营目标生成种草选题",
            "icon": "🎯",
            "color": "#1E3A5F"
        },
        "outline_agent": {
            "name": "📋 大纲规划",
            "description": "规划产品故事与选购指南结构",
            "icon": "📋",
            "color": "#7C3AED"
        },
        "writer_agent": {
            "name": "✍️ 文章写作",
            "description": "按渠道风格生成珠宝电商内容",
            "icon": "✍️",
            "color": "#059669"
        },
        "title_agent": {
            "name": "📰 标题优化",
            "description": "生成符合渠道规范的吸睛标题",
            "icon": "📰",
            "color": "#D97706"
        },
        "review_agent": {
            "name": "✅ 内容审核",
            "description": "审核广告法合规与材质描述准确性",
            "icon": "✅",
            "color": "#DC2626"
        },
        "finalize_agent": {
            "name": "🎉 最终处理",
            "description": "生成摘要和封面/首图文案",
            "icon": "🎉",
            "color": "#0891B2"
        }
    }
    
    def __init__(self):
        self.workflow_graph = self._generate_mermaid_graph()
    
    def _generate_mermaid_graph(self) -> str:
        """
        生成Mermaid格式的工作流图
        
        Returns:
            str: Mermaid格式的图表代码
        """
        graph = """```mermaid
flowchart TD
    subgraph 工作流
        A[🎯 选题生成] --> B[📋 大纲规划]
        B --> C[✍️ 文章写作]
        C --> D[📰 标题优化]
        D --> E{✅ 内容审核}
        E -->|通过| F[🎉 最终处理]
        E -->|不通过| C
        F --> G[📄 完成]
    end
    
    style A fill:#1E3A5F,color:#fff,stroke:#152A45
    style B fill:#7C3AED,color:#fff,stroke:#6D28D9
    style C fill:#059669,color:#fff,stroke:#047857
    style D fill:#D97706,color:#fff,stroke:#B45309
    style E fill:#DC2626,color:#fff,stroke:#B91C1C
    style F fill:#0891B2,color:#fff,stroke:#0E7490
    style G fill:#10B981,color:#fff,stroke:#059669
```"""
        return graph
    
    def get_workflow_graph(self) -> str:
        """
        获取工作流图
        
        Returns:
            str: Mermaid格式的图表代码
        """
        return self.workflow_graph
    
    def generate_execution_timeline(self, execution_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        生成执行时间线
        
        Args:
            execution_history: 执行历史列表
            
        Returns:
            List[Dict[str, Any]]: 时间线数据
        """
        timeline = []
        
        for i, history in enumerate(execution_history, 1):
            agent = history.get("agent", "")
            node_config = self.NODES.get(agent, {})
            
            timeline.append({
                "step": i,
                "agent": agent,
                "name": node_config.get("name", agent),
                "icon": node_config.get("icon", "❓"),
                "color": node_config.get("color", "#64748B"),
                "action": history.get("action", ""),
                "status": history.get("status", ""),
                "result": history.get("result", ""),
                "error": history.get("error", "")
            })
        
        return timeline
    
    def generate_node_status(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成节点状态信息
        
        Args:
            state: 工作流状态
            
        Returns:
            Dict[str, Any]: 节点状态信息
        """
        status = {
            "current_agent": state.get("current_agent", ""),
            "next_agent": state.get("next_agent", ""),
            "nodes": {}
        }
        
        # 检查每个节点的状态
        for node_id, config in self.NODES.items():
            node_status = {
                "name": config["name"],
                "icon": config["icon"],
                "color": config["color"],
                "status": "pending",  # pending, active, completed, failed
                "data": {}
            }
            
            # 根据state判断节点状态
            if state.get("status") == "completed":
                node_status["status"] = "completed"
            elif state.get("status") == "failed":
                if state.get("current_agent") == node_id:
                    node_status["status"] = "failed"
            elif state.get("current_agent") == node_id:
                node_status["status"] = "active"
            elif self._is_node_completed(node_id, state):
                node_status["status"] = "completed"
            
            # 添加节点数据
            node_status["data"] = self._get_node_data(node_id, state)
            
            status["nodes"][node_id] = node_status
        
        return status
    
    def _is_node_completed(self, node_id: str, state: Dict[str, Any]) -> bool:
        """
        检查节点是否已完成
        
        Args:
            node_id: 节点ID
            state: 工作流状态
            
        Returns:
            bool: 是否已完成
        """
        node_order = ["topic_agent", "outline_agent", "writer_agent", "title_agent", "review_agent", "finalize_agent"]
        
        try:
            node_index = node_order.index(node_id)
            
            # 检查当前节点
            current_index = node_order.index(state.get("current_agent", "")) if state.get("current_agent") else -1
            
            # 检查当前节点之前的节点
            if state.get("current_agent") == "finalize_agent" and node_index < 5:
                return True
            
            # 检查当前节点
            if node_index < current_index:
                return True
            
            # 检查具体数据
            if node_id == "topic_agent" and state.get("topics"):
                return True
            elif node_id == "outline_agent" and state.get("outline"):
                return True
            elif node_id == "writer_agent" and state.get("draft_content"):
                return True
            elif node_id == "title_agent" and state.get("optimized_title"):
                return True
            elif node_id == "review_agent" and state.get("review_result"):
                return True
            elif node_id == "finalize_agent" and state.get("final_content"):
                return True
            
        except ValueError:
            pass
        
        return False
    
    def _get_node_data(self, node_id: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        获取节点数据
        
        Args:
            node_id: 节点ID
            state: 工作流状态
            
        Returns:
            Dict[str, Any]: 节点数据
        """
        data = {}
        
        if node_id == "topic_agent":
            if state.get("topics"):
                data["topics"] = state["topics"][:3]  # 只显示前3个
                data["selected"] = state.get("selected_topic", "")
        
        elif node_id == "outline_agent":
            if state.get("outline"):
                outline = state["outline"]
                sections = outline.get("sections", [])
                data["sections"] = [s.get("title", "") for s in sections[:5]]
        
        elif node_id == "writer_agent":
            if state.get("draft_content"):
                data["word_count"] = len(state["draft_content"])
                data["preview"] = state["draft_content"][:200] + "..."
        
        elif node_id == "title_agent":
            if state.get("optimized_title"):
                data["title"] = state["optimized_title"]
            if state.get("title_options"):
                data["options"] = [t.get("title", "") for t in state["title_options"][:3]]
        
        elif node_id == "review_agent":
            if state.get("review_result"):
                data["result"] = state["review_result"]
                data["score"] = state.get("quality_score", 0)
                data["feedback"] = state.get("review_feedback", "")
        
        elif node_id == "finalize_agent":
            if state.get("final_content"):
                data["word_count"] = len(state["final_content"])
            if state.get("summary"):
                data["summary"] = state["summary"]
            if state.get("cover_text"):
                data["cover_text"] = state["cover_text"]
        
        return data
    
    def generate_agent_thought_chain(self, agent_thoughts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        生成Agent思考链
        
        Args:
            agent_thoughts: Agent思考列表
            
        Returns:
            List[Dict[str, Any]]: 思考链数据
        """
        chain = []
        
        for i, thought in enumerate(agent_thoughts, 1):
            chain.append({
                "step": i,
                "agent": thought.get("agent", ""),
                "thought": thought.get("thought", ""),
                "action": thought.get("action", ""),
                "timestamp": thought.get("timestamp", "")
            })
        
        return chain
    
    def format_state_summary(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        格式化状态摘要
        
        Args:
            state: 工作流状态
            
        Returns:
            Dict[str, Any]: 状态摘要
        """
        return {
            "task_id": state.get("task_id", ""),
            "status": state.get("status", ""),
            "current_agent": state.get("current_agent", ""),
            "next_agent": state.get("next_agent", ""),
            "revision_count": state.get("revision_count", 0),
            "user_goal": state.get("user_goal", ""),
            "selected_topic": state.get("selected_topic", ""),
            "optimized_title": state.get("optimized_title", ""),
            "review_result": state.get("review_result", ""),
            "quality_score": state.get("quality_score", 0),
            "created_at": state.get("created_at", ""),
            "updated_at": state.get("updated_at", ""),
            "completed_at": state.get("completed_at", "")
        }


# 全局实例
visualizer = WorkflowVisualizer()


def get_workflow_graph() -> str:
    """
    获取工作流图
    
    Returns:
        str: Mermaid格式的图表代码
    """
    return visualizer.get_workflow_graph()


def get_execution_timeline(execution_history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    获取执行时间线
    
    Args:
        execution_history: 执行历史列表
        
    Returns:
        List[Dict[str, Any]]: 时间线数据
    """
    return visualizer.generate_execution_timeline(execution_history)


def get_node_status(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    获取节点状态
    
    Args:
        state: 工作流状态
        
    Returns:
        Dict[str, Any]: 节点状态信息
    """
    return visualizer.generate_node_status(state)


def get_agent_thought_chain(agent_thoughts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    获取Agent思考链
    
    Args:
        agent_thoughts: Agent思考列表
        
    Returns:
        List[Dict[str, Any]]: 思考链数据
    """
    return visualizer.generate_agent_thought_chain(agent_thoughts)


def get_state_summary(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    获取状态摘要
    
    Args:
        state: 工作流状态
        
    Returns:
        Dict[str, Any]: 状态摘要
    """
    return visualizer.format_state_summary(state)