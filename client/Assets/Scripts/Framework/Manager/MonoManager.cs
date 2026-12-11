using UnityEngine;
using UnityEngine.Events;

/// <summary>
/// 公共Mono管理类
/// </summary>
public class MonoManager : SingletonMono<MonoManager>
{
    private event UnityAction updateEvent;
    private event UnityAction lateUpdateEvent;
    private event UnityAction fixedUpdateEvent;

    public void AddUpdateListener(UnityAction action)
    {
        updateEvent += action;
    }

    public void RemoveUpdateListener(UnityAction action)
    {
        updateEvent -= action;
    }

    public void AddLateUpdateListener(UnityAction action)
    {
        lateUpdateEvent += action;
    }

    public void RemoveLateUpdateListener(UnityAction action)
    {
        lateUpdateEvent -= action;
    }

    public void AddFixedUpdateListener(UnityAction action)
    {
        fixedUpdateEvent += action;
    }

    public void RemoveFixedUpdateListener(UnityAction action)
    {
        fixedUpdateEvent -= action;
    }

    private void Update()
    {
        updateEvent?.Invoke();
    }

    private void LateUpdate()
    {
        lateUpdateEvent?.Invoke();
    }

    private void FixedUpdate()
    {
        fixedUpdateEvent?.Invoke();
    }
}
