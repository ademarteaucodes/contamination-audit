"""The experiments behind every number in the paper.

Each experiment writes results/paper/<name>.json. They are listed in the order
the paper presents them, except where one reads the result of another.
"""

from .agreement import FilterAgreement
from .base import Experiment, Study
from .certification import Certification
from .code_domain import CodeDomain
from .collateral import CollateralLoss
from .combined import CombinedFilter
from .composition import Composition
from .denominators import Denominators
from .edit_size import EditSize
from .edit_type import EditType
from .embedding import EmbeddingFilter
from .flag_causes import FlagCauses
from .flag_counts import FlagCounts
from .frozen import FrozenPair
from .identification import Identification
from .llm_check import LLMCheck
from .loosening import Loosening
from .matched import MatchedCompetitions
from .mechanism import Mechanism
from .own_rules import OwnRules
from .phrases import PhraseAgreementSweep
from .planted import PlantedRecall
from .provenance import ControlProvenance
from .rankings import Rankings
from .rare_ngrams import RareNgramEvaluation
from .real_pairs import RealPairs
from .realistic import RealisticRecall
from .replication import NemotronReplication, Replication, TuluReplication
from .scaling import Scaling
from .stability import Stability
from .strata import Strata
from .transfer import NemotronTransfer
from .tuning import Tuning
from .validation import ControlValidation

EXPERIMENTS: dict[str, type[Experiment]] = {
    experiment.name: experiment
    for experiment in (
        ControlValidation,
        ControlProvenance,
        FlagCounts,
        FilterAgreement,
        CollateralLoss,
        Scaling,
        TuluReplication,
        NemotronReplication,
        MatchedCompetitions,
        Mechanism,
        Tuning,
        PhraseAgreementSweep,
        PlantedRecall,
        RareNgramEvaluation,
        EmbeddingFilter,
        CombinedFilter,
        RealisticRecall,
        Stability,
        FrozenPair,
        NemotronTransfer,
        RealPairs,
        Identification,
        Strata,
        Certification,
        Composition,
        CodeDomain,
        EditSize,
        EditType,
        Rankings,
        Denominators,
        Loosening,
        LLMCheck,
        FlagCauses,
        OwnRules,
    )
}

__all__ = ["EXPERIMENTS", "Experiment", "Replication", "Study"]
