#
# Action generate_data_combo_source: id and description of all records of a table
# input: table_name, optional filter (fetchxml <filter> element)
# Runs with the permissions of the caller.
#
def config():
    return {"raise_exception": True}

def execute(context, plugin_context, params, api):
    data=params.get('input')
    if data==None or data.get('table_name') in (None, ""):
        raise api.errors.BadRequest("missing input: table_name")

    table_name=data['table_name']
    filter=data.get('filter', "")

    try:
        meta=api.meta.table(table_name=table_name)
    except api.errors.TableMetaDataNotFound:
        raise api.errors.NotFound(f"Table {table_name} not found in meta data!")

    id_fld=meta['id_field_name']
    desc_fld=meta['desc_field_name']

    fetch=f"""
    <restapi type="select">
        <table name="{api.db.escape(meta['table_name'])}"/>
        <select>
            <field name="{api.db.escape(id_fld)}" alias="id" />
            <field name="{api.db.escape(desc_fld)}" alias="name" />
        </select>
        {filter}
        <orderby>
            <field name="{api.db.escape(desc_fld)}" sort="ASC"/>
        </orderby>
    </restapi>
    """

    rs=api.db.fetchxml(fetch, fetch_mode=0)
    params['output']['data_source']=rs.get_result()
