function oss_assert(a, b, tol, x1, x2, x3, x4, x5)
  % OSS_ASSERT (COND), (COND, MSG, ...), (OBSERVED, EXPECTED) or (OBSERVED, EXPECTED, TOL); TOL < 0 is relative.
  n = nargin;
  form = 0;
  if n == 1
    form = 1;
  elseif ischar(b) && islogical(a)
    form = 1;
  end
  if form == 1
    if isempty(a)
      error('oss:assert', 'oss_assert: the condition is empty');
    end
    if ~oss_all(a)
      error('oss:assert', 'oss_assert: the condition is false');
    end
    return
  end
  if n < 3
    tol = 0;
  end
  why = oss_difference(a, b, tol);
  if ~isempty(why)
    error('oss:assert', 'oss_assert: %s', why);
  end
end

function r = oss_all(x)
  x = double(full(x)) ~= 0;
  while numel(x) > 1
    x = all(x);
  end
  r = x;
end

function why = oss_difference(a, b, tol)
  why = '';
  if ischar(b)
    if ~ischar(a)
      why = ['class ' char(class(a)) ', expected char'];
    elseif ~isequal(size(a), size(b))
      why = 'the texts have different sizes';
    elseif ~isequal(a, b)
      why = 'the texts differ';
    end
    return
  end
  if iscell(b)
    if ~iscell(a)
      why = ['class ' char(class(a)) ', expected cell'];
    elseif ~isequal(size(a), size(b))
      why = 'the cell arrays have different sizes';
    else
      for k = 1:numel(b)
        why = oss_difference(a{k}, b{k}, tol);
        if ~isempty(why)
          return
        end
      end
    end
    return
  end
  if isa(b, 'struct')
    if ~isa(a, 'struct')
      why = ['class ' char(class(a)) ', expected struct'];
    elseif ~isequal(size(a), size(b))
      why = 'the structures have different sizes';
    else
      f = fieldnames(b);
      if numel(fieldnames(a)) ~= numel(f)
        why = 'the structures have different fields';
        return
      end
      for m = 1:numel(f)
        if ~isfield(a, f{m})
          why = 'the structures have different fields';
          return
        end
      end
      for k = 1:numel(b)
        for m = 1:numel(f)
          p = a(k);
          q = b(k);
          why = oss_difference(p.(f{m}), q.(f{m}), tol);
          if ~isempty(why)
            return
          end
        end
      end
    end
    return
  end
  if isa(b, 'function_handle')
    if ~isequal(a, b)
      why = 'the function handles differ';
    end
    return
  end
  if ~(isnumeric(b) || islogical(b))
    if ~isequal(a, b)
      why = ['the values of class ' char(class(b)) ' differ'];
    end
    return
  end
  if ~(isnumeric(a) || islogical(a) || ischar(a))
    why = ['class ' char(class(a)) ', expected ' char(class(b))];
    return
  end
  if ~isequal(size(a), size(b))
    why = ['size ' mat2str(size(a)) ', expected ' mat2str(size(b))];
    return
  end
  if isequal(tol, 0) && ~strcmp(class(a), class(b))
    why = ['class ' char(class(a)) ', expected ' char(class(b))];
    return
  end
  if isempty(b)
    return
  end
  if isequal(tol, 0) && isequal(a, b)
    return
  end
  a = double(full(a));
  b = double(full(b));
  if ~isreal(a) || ~isreal(b)
    why = oss_values(real(a), real(b), tol, abs(b));
    if isempty(why)
      why = oss_values(imag(a), imag(b), tol, abs(b));
    end
    return
  end
  why = oss_values(a, b, tol, abs(b));
end

function why = oss_values(a, b, tol, scale)
  why = '';
  both = isnan(a) & isnan(b);
  special = isnan(a) | isnan(b) | isinf(a) | isinf(b);
  tol = double(full(tol));
  err = abs(a - b);
  if isequal(size(tol), [1 1]) && oss_all(tol < 0)
    limit = abs(tol) * (scale + double(scale == 0));
  else
    limit = abs(tol);
  end
  ok = (a == b) | both | ((err <= limit) & ~special);
  if ~oss_all(ok)
    while numel(err) > 1
      err = max(err);
    end
    why = sprintf('the values differ by up to %g', err);
  end
end
