import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import polars as pl
    from datetime import date

    database = mo.notebook_dir() / "database.duckdb"

    def ask(sql):
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()

    return ask, date, mo


@app.cell
def _(date):
    as_of = date(2026, 11, 7)
    return (as_of,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Babson Bean Café: Business Questions

    Every "last 30 days" counts back from `as_of` (2026-11-07). "Last month" is the last full calendar month before it: October 2026.

    ## The Answers
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ###1. What are the three best selling products last month, by units?
    """)
    return


@app.cell
def _(as_of, ask):
    ask(f"""
            SELECT
                p.name          AS product,
                SUM(l.quantity) AS units_sold,
                RANK() OVER (ORDER BY SUM(l.quantity) DESC) AS rank
            FROM order_lines AS l
            JOIN orders   AS o ON o.order_id   = l.order_id
            JOIN products AS p ON p.product_id = l.product_id
            WHERE o.ordered_at >= date_trunc('month', DATE '{as_of}') - INTERVAL 1 MONTH
              AND o.ordered_at <  date_trunc('month', DATE '{as_of}')
            GROUP BY p.name
            QUALIFY rank <= 3  
            ORDER BY units_sold DESC
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.Revenue, cost, and margin by menu category, with what the options earned counted in, each option under the category of the product on its line
    """)
    return


@app.cell
def _(ask):
    ask("""
            WITH options_per_line AS (
                SELECT lo.line_id,
                       SUM(lo.price_charged) AS option_price,
                       SUM(op.cost)          AS option_cost
                FROM line_options AS lo
                JOIN options AS op ON op.option_id = lo.option_id
                GROUP BY lo.line_id
            ),
            by_category AS (
                SELECT p.category,
                       SUM(l.quantity * (l.unit_price + COALESCE(opl.option_price, 0))) AS revenue,
                       SUM(l.quantity * (p.cost       + COALESCE(opl.option_cost, 0)))  AS cost
                FROM order_lines AS l
                JOIN products AS p ON p.product_id = l.product_id
                LEFT JOIN options_per_line AS opl ON opl.line_id = l.line_id
                GROUP BY p.category
            )
            SELECT category, revenue, cost,
                   revenue - cost                              AS margin,
                   ROUND(100 * (revenue - cost) / revenue, 1)  AS margin_pct
            FROM by_category
            ORDER BY revenue DESC
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.Which members spend more than the average member, and how many orders, how much in total, and how much per order?
    """)
    return


@app.cell
def _(ask):
    ask("""
            WITH order_totals AS (
                SELECT l.order_id,
                       SUM(l.quantity * (l.unit_price + COALESCE(opl.option_price, 0))) AS order_total
                FROM order_lines AS l
                LEFT JOIN (SELECT line_id, SUM(price_charged) AS option_price
                           FROM line_options GROUP BY line_id) AS opl
                       ON opl.line_id = l.line_id
                GROUP BY l.order_id
            ),
            member_spend AS (
                SELECT m.member_id, m.first_name,
                       COUNT(o.order_id)              AS orders,
                       SUM(ot.order_total)            AS total_spent,
                       ROUND(AVG(ot.order_total), 2)  AS avg_order
                FROM members AS m
                JOIN orders       AS o  ON o.member_id = m.member_id
                JOIN order_totals AS ot ON ot.order_id = o.order_id
                GROUP BY m.member_id, m.first_name
            )
            SELECT *
            FROM member_spend
            WHERE total_spent > (SELECT AVG(total_spent) FROM member_spend)   -- subquery
            ORDER BY total_spent DESC
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4. Every order's payments checked against its total, and a list of the orders where they do not match
    """)
    return


@app.cell
def _(ask):
    ask("""
            WITH order_totals AS (
                SELECT l.order_id,
                       SUM(l.quantity * (l.unit_price + COALESCE(opl.option_price, 0))) AS order_total
                FROM order_lines AS l
                LEFT JOIN (SELECT line_id, SUM(price_charged) AS option_price
                           FROM line_options GROUP BY line_id) AS opl
                       ON opl.line_id = l.line_id
                GROUP BY l.order_id
            ),
            paid AS (
                SELECT order_id, SUM(amount) AS total_paid
                FROM payments
                GROUP BY order_id
            )
            SELECT ot.order_id, ot.order_total, p.total_paid,
                   p.total_paid - ot.order_total AS difference
            FROM order_totals AS ot
            LEFT JOIN paid AS p ON p.order_id = ot.order_id
            WHERE p.total_paid IS NULL OR p.total_paid <> ot.order_total
            ORDER BY ot.order_id
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5. The members who joined and have never ordered.
    """)
    return


@app.cell
def _(ask):
    ask("""
            SELECT m.member_id, m.first_name, m.join_date
            FROM members AS m
            LEFT JOIN orders AS o ON o.member_id = m.member_id
            WHERE o.order_id IS NULL
            ORDER BY m.join_date
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 6. The share of orders paid at least partly with points, for each month.
    """)
    return


@app.cell
def _(ask):
    ask("""
            WITH order_flags AS (
                SELECT o.order_id,
                       date_trunc('month', o.ordered_at)::DATE              AS month,
                       MAX(CASE WHEN p.method = 'points' THEN 1 ELSE 0 END) AS used_points
                FROM orders AS o
                JOIN payments AS p ON p.order_id = o.order_id
                GROUP BY o.order_id, month
            )
            SELECT month,
                   COUNT(*)                                       AS orders,
                   SUM(used_points)                               AS orders_with_points,
                   ROUND(100.0 * SUM(used_points) / COUNT(*), 1)  AS pct_with_points
            FROM order_flags
            GROUP BY month
            ORDER BY month
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 7. The products, available today or not, that have not sold in the last 60 days.
    """)
    return


@app.cell
def _(as_of, ask):
    ask(f"""
            SELECT p.name, p.category, p.available_today,
                   (SELECT MAX(o.ordered_at)::DATE
                    FROM order_lines AS l
                    JOIN orders AS o ON o.order_id = l.order_id
                    WHERE l.product_id = p.product_id)            AS last_sold
            FROM products AS p
            WHERE p.product_id NOT IN (
                SELECT l.product_id
                FROM order_lines AS l
                JOIN orders AS o ON o.order_id = l.order_id
                WHERE o.ordered_at >= DATE '{as_of}' - INTERVAL 59 DAY   -- 60 days ending on as_of
                  AND o.ordered_at <  DATE '{as_of}' + INTERVAL 1 DAY
            )
            ORDER BY last_sold NULLS FIRST
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 8. For each coffee and tea product, the average number of options on its lines, counting a line with no options as zero
    """)
    return


@app.cell
def _(ask):
    ask("""
            SELECT p.name, p.category,
                   COUNT(DISTINCT l.line_id)                                  AS lines,
                   COUNT(lo.option_id)                                        AS options_added,
                   ROUND(COUNT(lo.option_id) / COUNT(DISTINCT l.line_id), 2)  AS avg_options_per_line
            FROM products AS p
            JOIN order_lines AS l ON l.product_id = p.product_id
            LEFT JOIN line_options AS lo ON lo.line_id = l.line_id  
            WHERE p.category IN ('coffee', 'tea')
            GROUP BY p.name, p.category
            ORDER BY avg_options_per_line DESC
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 9.(My Own) Each month, what share of orders and revenue comes from customers who are not loyalty members?
    """)
    return


@app.cell
def _(ask):
    ask("""
            WITH order_totals AS (
                SELECT l.order_id,
                       SUM(l.quantity * (l.unit_price + COALESCE(opl.option_price, 0))) AS order_total
                FROM order_lines AS l
                LEFT JOIN (SELECT line_id, SUM(price_charged) AS option_price
                           FROM line_options GROUP BY line_id) AS opl
                       ON opl.line_id = l.line_id
                GROUP BY l.order_id
            )
            SELECT date_trunc('month', o.ordered_at)::DATE                        AS month,
                   COUNT(*)                                                       AS orders,
                   COUNT(*) FILTER (WHERE o.member_id IS NULL)                    AS non_member_orders,
                   ROUND(100.0 * COUNT(*) FILTER (WHERE o.member_id IS NULL)
                         / COUNT(*), 1)                                           AS pct_orders_non_member,
                   SUM(ot.order_total)                                            AS revenue,
                   ROUND(100 * SUM(ot.order_total) FILTER (WHERE o.member_id IS NULL)
                         / SUM(ot.order_total), 1)                                AS pct_revenue_non_member
            FROM orders AS o
            JOIN order_totals AS ot ON ot.order_id = o.order_id
            GROUP BY month
            ORDER BY month
        """),
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 10. (My own) Which members still have loyalty points but have not ordered in the last 30 days?
    """)
    return


@app.cell
def _(as_of, ask):
    ask(f"""
            SELECT m.member_id, m.first_name, m.points_balance,
                   MAX(o.ordered_at)::DATE                      AS last_order,
                   DATE '{as_of}' - MAX(o.ordered_at)::DATE     AS days_since_last_order
            FROM members AS m
            LEFT JOIN orders AS o ON o.member_id = m.member_id
            WHERE m.points_balance > 0
            GROUP BY m.member_id, m.first_name, m.points_balance
            HAVING MAX(o.ordered_at) IS NULL                                 
                OR MAX(o.ordered_at) < DATE '{as_of}' - INTERVAL 29 DAY       
            ORDER BY m.points_balance DESC
        """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #1. How I Know these Numbers are Right
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #2.Working with the Agent
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #3.Reading it Back
    **Question:** Question 8, the average number of options on each coffee and tea product's lines. It joins three tables: `products`, `order_lines` and `line_options`.

    **My prediction, before running any joins:** the joins will produce about several thousand rows, because each product can appear in many order lines, and each order line can have multiple options, so the join multiplies rows across all three tables rather than just matching one-to-one.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #4. Going Further
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    #5. Time Spent
    """)
    return


if __name__ == "__main__":
    app.run()
