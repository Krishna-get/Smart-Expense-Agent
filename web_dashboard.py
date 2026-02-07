import streamlit as st
import pandas as pd
from planning.mcp_server import mcp_server

st.set_page_config(page_title="ArmorIQ Verification Platform", layout="wide")

st.title("🛡️ Smart Expense Agent - Verification Platform")

col1, col2 = st.columns(2)

with col1:
    st.header("🔬 Live Verification")
    user_input = st.text_input("Test a Request:", "Pay my electricity bill of ₹2,500")
    if st.button("Run Verification"):
        # Import and run your agent here
        from agent import create_agent
        agent = create_agent("demo_user")
        with st.spinner("Agent Reasoning..."):
            result = agent.process_request(user_input)
        
        if result["final_status"] == "approved":
            st.success(f"✅ Transaction Approved: {result['agent_response']['reasoning']}")
        else:
            st.error(f"🚫 Transaction Blocked: {result['mcp_result']['validation']['message']}")

with col2:
    st.header("📋 MCP Audit Trail")
    # Fetch logs from your data_store
    logs = mcp_server.get_audit_trail("demo_user")
    
    if logs:
        data = []
        for log in logs:
            data.append({
                "Time": log.timestamp,
                "Request": log.user_request,
                "Status": "✅ PASS" if log.mcp_validation_result.is_valid else "🚫 BLOCK",
                "Reason": log.mcp_validation_result.message
            })
        st.dataframe(pd.DataFrame(data))
    else:
        st.info("No audit logs found yet.")