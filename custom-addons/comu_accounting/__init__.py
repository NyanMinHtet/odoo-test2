# Part of Odoo. See LICENSE file for full copyright and licensing details.
#
# comu_accounting -- accounting engine for Odoo Community Edition.
#
# Bank reconciliation, deferred entries and financial reporting. Features are
# grouped into subpackages under models/, wizard/, views/, data/, security/
# and static/.

import logging

from odoo import Command

from . import demo
from . import models
from . import wizard
from . import controllers

_logger = logging.getLogger(__name__)



def _comu_accounting_post_init(env):
    """Dispatcher for the three post-init steps.

    Order is significant: the deferred accounts must exist before the
    tax-return journal and company flags are added, and onboarding consumes
    that journal last.
    """
    _post_init_deferred_accounts(env)
    _post_init_tax_returns(env)
    _post_init_onboarding(env)


def uninstall_hook(env):
    """Restore the stock Odoo Community ``account`` group definitions.

    Leaves behind a clean Community install: group names and implied_ids are
    reverted and the accounting menus are re-parented under Invoicing.
    """
    # --- clear the basic group and unlink it from the manager --------------
    group_basic = env.ref('account.group_account_basic')
    group_manager = env.ref('account.group_account_manager')
    if group_basic:
        group_basic.write({'user_ids': [Command.clear()]})
        group_manager.write({'implied_ids': [Command.unlink(group_basic.id)]})

    # --- revert the groups this addon renamed ------------------------------
    try:
        group_user = env.ref("account.group_account_user")
        group_user.write({
            'name': "Show Full Accounting Features",
            'implied_ids': [(3, env.ref('account.group_account_invoice').id)],
        })
        group_readonly = env.ref("account.group_account_readonly")
        group_readonly.write({'name': "Show Full Accounting Features - Readonly"})
    except ValueError as e:
        _logger.warning(e)

    try:
        group_manager = env.ref("account.group_account_manager")
        group_manager.write({'name': "Billing Manager",
                             'implied_ids': [(4, env.ref("account.group_account_invoice").id),
                                             (3, env.ref("account.group_account_readonly").id),
                                             (3, env.ref("account.group_account_user").id)]})
    except ValueError as e:
        _logger.warning(e)

    # make the accounting features disappear (magic)
    env.ref("account.group_account_user").write({'user_ids': [(5, False, False)]})
    env.ref("account.group_account_readonly").write({'user_ids': [(5, False, False)]})

    # this menu should always be there, as the module depends on account.
    invoicing_menu = env.ref("account.menu_finance")
    for menu_xmlids in [
        "account.menu_finance_receivables",
        "account.menu_finance_payables",
        "account.menu_finance_entries",
        "account.menu_finance_reports",
        "account.menu_finance_configuration",
        "account.menu_board_journal_1",
    ]:
        try:
            env.ref(menu_xmlids).parent_id = invoicing_menu
        except ValueError as e:
            _logger.warning(e)
