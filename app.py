import streamlit as st
from analyzer import analyze_chart
from scorer import calculate_score

st.set_page_config(page_title="Fact Checker", layout="wide")

st.title("📊 Algorithmic Fact-Checking Tool")

mode = st.radio("Select Mode:", ["Single Analysis", "Compare Charts"])


# ===============================
# SINGLE ANALYSIS
# ===============================
if mode == "Single Analysis":

    file = st.file_uploader("Upload Chart", type=["png", "jpg", "jpeg"])

    if file:
        img = file.read()
        st.image(img, use_container_width=True)

        if st.button("Analyze"):

            result = analyze_chart(img)
            score, explanation, issues, chart_type = calculate_score(result)

            # COLOR LOGIC
            if score >= 80:
                color = "green"
                label = "🟢 High Integrity"
            elif score >= 50:
                color = "orange"
                label = "🟡 Medium Integrity"
            else:
                color = "red"
                label = "🔴 Low Integrity"

            st.markdown(f"## Integrity Score: :{color}[{score}/100]")
            st.progress(score / 100)
            st.write(label)

            if score < 70:
                st.error("⚠️ Misleading visualization detected")
            elif score < 90:
                st.warning("⚠️ Potential issue detected")
            else:
                st.success("✅ Visualization looks reliable")

            st.write(f"**Chart Type:** {chart_type}")

            st.subheader("Issues")
            st.write(issues if issues else "No issues")

            st.subheader("Explanation")
            st.write(explanation)


# ===============================
# COMPARISON MODE
# ===============================
else:

    col1, col2 = st.columns(2)

    with col1:
        file1 = st.file_uploader("Chart 1", type=["png", "jpg"], key="c1")

    with col2:
        file2 = st.file_uploader("Chart 2", type=["png", "jpg"], key="c2")

    if file1 and file2:

        img1 = file1.read()
        img2 = file2.read()

        col1, col2 = st.columns(2)

        with col1:
            st.image(img1, caption="Chart 1", use_container_width=True)

        with col2:
            st.image(img2, caption="Chart 2", use_container_width=True)

        if st.button("Compare"):

            r1 = analyze_chart(img1)
            s1, e1, i1, t1 = calculate_score(r1)

            r2 = analyze_chart(img2)
            s2, e2, i2, t2 = calculate_score(r2)

            # TYPE CHECK
            if t1 != t2:
                st.error("⚠️ Charts are of different types. Comparison not valid.")
                st.write(f"Chart 1: {t1}")
                st.write(f"Chart 2: {t2}")

            else:
                st.subheader("📊 Comparison Results")

                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"Chart 1 Score: {s1}")
                    st.progress(s1 / 100)

                with col2:
                    st.write(f"Chart 2 Score: {s2}")
                    st.progress(s2 / 100)

                diff = abs(s1 - s2)
                st.metric("Score Difference", diff)

                if diff < 10:
                    st.info("Both charts are similar")
                elif s1 > s2:
                    st.success("Chart 1 is more reliable")
                else:
                    st.success("Chart 2 is more reliable")

                st.subheader("Issues Comparison")

                col1, col2 = st.columns(2)

                with col1:
                    st.write("Chart 1 Issues:", i1 if i1 else "None")

                with col2:
                    st.write("Chart 2 Issues:", i2 if i2 else "None")