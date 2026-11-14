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

    return date, mo


@app.cell
def _(date):
    as_of = date(2026, 11, 7)
    return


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
