
def filter_products(df, filter_by_product):
    """
    filter_by_product can be:
      - "ALL" -> return df as is
      - "Frido Socks" -> exact match
      - "Frido Socks,3D Posture Plus Ergonomic Chair" -> comma separated list
    """
    if not filter_by_product or filter_by_product.upper()=="ALL":
        return df
    search=filter_by_product.strip().lower()
    df["_P"]=df["PRODUCT"].str.lower()
    filtered=df[df["_P"].str.contains(search)]
    return filtered.drop(columns=["_P"]).reset_index(drop=True)
