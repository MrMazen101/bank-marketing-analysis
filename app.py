import altair as alt
import streamlit as st

from analysis import GROUPINGS, add_groups, compare_methods, deposit_rate, load_clients, missing_values

st.set_page_config(page_title="Bank Marketing Analysis", page_icon="🏦", layout="wide")


@st.cache_data
def get_clients():
    return add_groups(load_clients())


clients = get_clients()
overall = (clients["deposit"] == "yes").mean()

st.title("🏦 Bank Marketing Analysis")
st.write("Which clients opened a term deposit after a phone campaign?")

cells = st.columns(3)
cells[0].metric("Clients called", f"{len(clients):,}")
cells[1].metric("Opened a deposit", f"{overall:.1%}")
cells[2].metric("Contacted before", f"{(clients['contacted_before'] == 'yes').mean():.1%}")

findings, quality = st.tabs(["Who said yes?", "Missing values"])

with findings:
    choice = st.selectbox("Compare clients by", list(GROUPINGS), format_func=GROUPINGS.get)
    rates = deposit_rate(clients, choice).reset_index()
    rates[choice] = rates[choice].astype(str)
    ordered = clients[choice].dtype == "category"
    bars = alt.Chart(rates).mark_bar(color="#2563eb").encode(
        x=alt.X("rate:Q", title="Opened a deposit", axis=alt.Axis(format="%"), scale=alt.Scale(domain=[0, 1])),
        y=alt.Y(f"{choice}:N", title=None, sort=list(rates[choice]) if ordered else "-x"),
        tooltip=[
            alt.Tooltip(f"{choice}:N", title=GROUPINGS[choice]),
            alt.Tooltip("rate:Q", title="Opened a deposit", format=".1%"),
            alt.Tooltip("clients:Q", title="Clients", format=","),
        ],
    )
    average = alt.Chart(rates).mark_rule(color="#f97316", strokeDash=[6, 4], size=2).encode(x=alt.datum(overall))
    st.altair_chart(bars + average, use_container_width=True)
    st.caption("The dashed line is the average for all clients.")
    if choice == "call_length":
        st.warning("Call length is only known after the call, so it cannot help choose who to call.")

with quality:
    st.write("Values recorded as \"unknown\" are treated as missing.")
    left, right = st.columns([1, 2])
    left.dataframe(missing_values(clients).style.format({"share": "{:.1%}"}))
    right.dataframe(compare_methods(clients).style.format({"clients": "{:,}", "deposit_rate": "{:.1%}"}))
    st.info("Dropping incomplete rows raises the deposit rate, because clients with missing details said no more "
            "often. Filling the gaps keeps every client and leaves the rate unchanged.")
